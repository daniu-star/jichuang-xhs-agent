const $ = s => document.querySelector(s);
const $$ = s => [...document.querySelectorAll(s)];
let currentJob = null;
let pendingPublishJobId = null;
let currentPublishSession = null;
let publishWorkbench = null;
let publishSelectedJobId = null;
let publishPolishSuggestion = null;
let publishStep = 1;
let accountPromptKey = "";
let publishRunModeTouched = false;
let publishStarting = false;
let currentWebModelRun = null;
let signalRequestId = 0;
let currentCollectionRunId = "";
let collectionRuns = [];
let predictionRequestId = 0;
let predictionTimer = null;
let topicGenerationTaskId = null;
let topicGenerationPending = false;
let topicProgressVisual = 0;
let topicGenerationStartedAt = 0;
let jobDraftPollToken = 0;
const sleep = ms => new Promise(resolve => setTimeout(resolve, ms));
// 选题卡一次生成的数量：按钮文案与请求参数都从这里取，避免两处硬编码不一致
const TOPIC_GENERATE_LIMIT = 5;

// ---- 统一轮询调度：页面隐藏时暂停，回到前台自动恢复 --------------------------
// 五个轮询器（网页 AI、发布会话、Cookie 登录、采集账号登录、视觉学习）都走这里，
// 避免切到后台后继续每 2 秒打一次接口。
const pollJobs = new Map();
let pageVisible = !document.hidden;
function pollArm(job){
  if(job.timer||!job.running||!pageVisible)return;
  job.timer=setTimeout(async()=>{
    job.timer=null;
    try{await job.tick();}catch(_error){/* 单次失败不终止轮询，由 tick 自己决定何时 stopPolling */}
    // tick 里可能已经 stopPolling 或重新 startPolling（同名声明的 job 已被替换），
    // 这时旧 job 不能再续一次，否则会出现两个定时器叠跑。
    if(pollJobs.get(job.name)!==job)return;
    pollArm(job);
  },job.delay);
}
function startPolling(name,tick,delay=2000){
  const prev=pollJobs.get(name);
  if(prev&&prev.timer){clearTimeout(prev.timer);prev.timer=null;}
  const job={name,tick,delay,running:true,timer:null};
  pollJobs.set(name,job);
  pollArm(job);
  return job;
}
function stopPolling(name){
  const job=pollJobs.get(name);if(!job)return;
  job.running=false;
  if(job.timer){clearTimeout(job.timer);job.timer=null;}
}
function pausePolling(){
  pageVisible=false;
  pollJobs.forEach(job=>{if(job.timer){clearTimeout(job.timer);job.timer=null;}});
}
function resumePolling(){
  pageVisible=true;
  pollJobs.forEach(job=>pollArm(job));
}
document.addEventListener("visibilitychange",()=>{document.hidden?pausePolling():resumePolling();});

// ---- 切页取消：离开视图时取消上一视图的在途请求 -----------------------------
// 与脏检查互补：脏检查防"同任务被覆盖"，这里防"上一个视图的慢响应写进新视图"。
let viewAbort=null,viewGeneration=0;
function beginViewRequests(){
  if(viewAbort){try{viewAbort.abort();}catch(_error){}}
  viewAbort=typeof AbortController==="function"?new AbortController():null;
  viewGeneration+=1;
  return viewAbort;
}
// 视图级取数：请求挂到当前视图的 signal 上，切页即取消。
// 表单保存等用户主动发起的写请求不要用它，避免用户切页时把写入打断。
function viewApi(path,options={}){
  const signal=viewAbort&&viewAbort.signal;
  return api(path,signal?{...options,signal}:options);
}
function isViewCancelled(error){
  return Boolean(error&&(error.cancelled||(error.name==="AbortError"&&String(error.message||"").indexOf("取消")!==-1)));
}

// 统一走 ui.js 的请求层：15s 超时 + AbortController，错误对象带 path/status/detail。
async function api(path, options = {}) {
  return UI.request(path, options);
}
function toast(message, error=false) {
  const el=$("#toast"); if(!el)return;
  el.textContent=message; el.className=`toast show${error?" error":""}`;
  // 失败提示必须能被读屏播报；成功提示用 polite，避免打断。
  el.setAttribute("role",error?"alert":"status");
  el.setAttribute("aria-live",error?"assertive":"polite");
  clearTimeout(window.toastTimer);
  window.toastTimer=setTimeout(()=>{
    el.className="toast";
    el.setAttribute("role","status");
    el.setAttribute("aria-live","polite");
  },error?6000:3000);
}
// 全站唯一的转义实现，定义在 ui.js（UI.escapeHtml），这里只做别名，避免两份实现漂移。
function escapeHtml(value=""){return UI.escapeHtml(value);}
function escapeAttr(value=""){return escapeHtml(value);}
const metricMeta = {
  save_rate:["收藏","收藏率"],like_rate:["点赞","点赞率"],
  valid_comment_rate:["评论","有效评论率"],share_rate:["转发","转发率"]
};
function percent(value,digits=1){return value==null?"—":`${(Number(value)*100).toFixed(digits)}%`;}
function renderPotentialCells(prediction,compact=false){
  if(!prediction)return '<div class="muted">等待完成特征分析</div>';
  return Object.entries(metricMeta).map(([key,labels])=>{
    const item=prediction.predictions[key];
    const dominant=prediction.dominant_potential===key;
    return `<div class="${compact?"potential-chip":"potential-card"}${dominant?" is-dominant":""}">
      <span>${labels[0]}排序分</span><b>${Math.round(item.potential_score*100)}</b>
      <small>${compact?`基线预估 ${percent(item.expected)}`:`基线预估 ${percent(item.expected)} · ${percent(item.low)}—${percent(item.high)}`}</small>
      ${compact?"":`<em>${item.cohort_percentile==null?"队列样本不足":`队列前 ${Math.max(1,Math.round((1-item.cohort_percentile)*100))}%`}</em>`}
    </div>`;
  }).join("");
}
function formatCount(value){
  if(value===null||value===undefined||value==="")return "—";
  const text=String(value).trim();
  const number=Number(text.replace(/,/g,""));
  // 非数值文本（平台常见「1.2万」「10万+」）会原样进 innerHTML，必须先转义。
  if(!Number.isFinite(number))return escapeHtml(text);
  if(number>=100000000)return `${(number/100000000).toFixed(1).replace(/\.0$/,"")}亿`;
  if(number>=10000)return `${(number/10000).toFixed(1).replace(/\.0$/,"")}万`;
  return String(number);
}
function signalCountsHtml(metrics){
  const items=[
    ["liked","赞"],["collected","藏"],["comments","评"],["shares","转"],
  ];
  return `<div class="signal-counts" aria-label="平台互动数据">${items.map(([key,label])=>{
    const value=metrics?.[key];
    const missing=value===null||value===undefined||value==="";
    return `<span class="${missing?"is-missing":""}" title="${missing?"平台列表未返回该字段；补全详情后显示":"平台笔记累计数据"}"><b>${formatCount(value)}</b><small>${label}</small></span>`;
  }).join("")}</div>`;
}

// ---- 统一的四态加载与视图守卫 -------------------------------------------
// 视图容器是否仍属于当前激活的 tab：切走后的慢响应不得再改动隐藏视图。
function viewIsActive(el){
  const module=el&&el.closest?el.closest(".workspace-module"):null;
  return !module||module.classList.contains("is-active");
}
// 所有按容器加载的视图走这里：loading → empty/error/ok，error 自带失败接口、后端 detail 与重试。
async function loadInto(config){
  const el=typeof config.el==="string"?$(config.el):config.el;
  if(!el)return null;
  const path=config.path;
  const method=config.method||"GET";
  const step=config.step||"";
  const retry=()=>loadInto(config);
  if(config.loadingHtml){
    el.dataset.state="loading";
    el.innerHTML=config.loadingHtml;
  }else{
    UI.state(el,{state:"loading",path,method,step,message:config.loadingText,retry});
  }
  try{
    const data=await viewApi(path,config.options||{});
    if(config.emptyWhen&&config.emptyWhen(data)){
      UI.state(el,{state:"empty",path,method,step,title:config.emptyTitle,hint:config.emptyHint,retry});
      if(config.onEmpty)config.onEmpty(data,el);
      return data;
    }
    if(config.skipWhenHidden&&!viewIsActive(el))return data;
    UI.state(el,{state:"ok",path,method,step});
    if(config.render)config.render(data,el);
    return data;
  }catch(error){
    // 切页导致的取消不是失败：既不写错误卡也不弹 toast，避免新视图被旧视图的报错污染。
    if(isViewCancelled(error))return null;
    if(config.skipWhenHidden&&!viewIsActive(el))return null;
    UI.state(el,{state:"error",path,method,step,error,retry});
    if(config.toastOnError!==false)toast(`${step||"数据"}加载失败：${error.message}`,true);
    return null;
  }
}

const pageMeta = {
  signals:["采集","信号采集"],trends:["选题","选题工作台"],
  factory:["生产","内容工厂"],publish:["发布","发布中心"],
  calendar:["运营","内容日历"],
  ops:["复盘","运营日报"],risk:["复盘","风险与异常"],
  accounts:["资料","目标账号"],knowledge:["资料","知识中心"],
  profile:["设置","经营简报"]
};
let lastHealth = null;
function showView(name){
  if(name==="topics")name="trends";
  // 切页先取消上一视图的在途取数，避免旧响应回来覆盖新视图。
  beginViewRequests();
  $$(".workspace-module").forEach(el=>el.classList.toggle("is-active",el.id===`view-${name}`));
  $$(".nav-item").forEach(el=>el.classList.toggle("is-active",el.dataset.view===name));
  const meta=pageMeta[name]||["即创","即创"];
  $("#page-kicker").textContent=meta[1];
  $("#page-title").textContent=meta[1];
  const groupEl=$("#breadcrumb-group"); if(groupEl)groupEl.textContent=meta[0];
  document.body.classList.remove("nav-open");
  window.scrollTo({top:0,behavior:"auto"});
  if(name==="signals")loadCollectionRuns();
  if(name==="trends"){loadTopics();loadPlanner();}
  if(name==="factory"){loadJobs();loadVisualLearning();} if(name==="publish")loadPublishCenter();
  if(name==="calendar"&&window.loadCalendarView)loadCalendarView();
  if(name==="ops")loadCreatorStatus(false);
  document.dispatchEvent(new CustomEvent("jicreate:view",{detail:{name}}));
}
document.addEventListener("click",event=>{
  const jump=event.target.closest("[data-go-profile]");
  if(jump){
    showView("profile");
    const form=$("#profile-form");
    const field=form&&form.querySelector(".core-field textarea, textarea, input");
    if(field){field.focus({preventScroll:true});field.scrollIntoView({block:"center",behavior:"smooth"});}
    return;
  }
  const target=event.target.closest("[data-view]"); if(target)showView(target.dataset.view);
});
$("#mobile-menu").addEventListener("click",()=>document.body.classList.toggle("nav-open"));
$("[data-theme-toggle]").addEventListener("click",()=>{document.body.classList.toggle("light");localStorage.setItem("jicreate-theme",document.body.classList.contains("light")?"light":"dark");});
if(localStorage.getItem("jicreate-theme")==="light")document.body.classList.add("light");

async function loadHealth(){
  // 能力判定统一取 /api/health 的 readiness：status/mode/blocking_reasons。
  // 未就绪时必须显示「未就绪（原因）」，不能把接口存在或核心组件已装载当成能力已验证。
  const readinessLabels={ready:"已就绪",degraded:"降级",not_ready:"未就绪"};
  const modeLabels={real:"真实运营",sandbox:"沙盒演练",offline:"本机离线"};
  try{
    const h=await api("/api/health"); lastHealth=h;
    const readiness=h.readiness||{};
    const readinessStatus=readiness.status||h.status||"unknown";
    const ready=readiness.ready===true&&readinessStatus==="ready";
    const mode=readiness.mode||h.mode||"unknown";
    const modeLabel=modeLabels[mode]||mode;
    const blocking=readiness.blocking_reasons||h.blocking_reasons||[];
    const chunks=Number(h.rag.chunks||0).toLocaleString();
    const navKnowledge=$("#nav-knowledge-count"); if(navKnowledge)navKnowledge.textContent=chunks;
    const p=h.publisher;
    const pReady=p.playwright_installed&&p.creator_cookie_ready&&p.publish_enabled;
    $("#top-status").textContent=pReady?"知识库 · 采集 · 发布链路已装载":(blocking.length?`本地工作台可用 · ${blocking.length} 项能力未就绪`:"本地工作台已就绪");
    const proxyLabel=h.xhs.proxy_mode==="system"?"系统代理":h.xhs.proxy_mode==="manual"?"手动代理":"直连";
    const xhsPanel=$("#xhs-panel-status"); if(xhsPanel)xhsPanel.textContent=h.xhs.ready?`已连接 · ${proxyLabel}`:"待连接";
    $("#publisher-status-chip").textContent=pReady?"浏览器发布已就绪":"发布链路待检查";
    $("#agent-health-dot").classList.toggle("ok",ready);
    $("#agent-health-text").textContent=ready?`能力已就绪 · ${modeLabel}`:`能力未就绪（${blocking.length} 项阻断）`;
    $("#agent-health-detail").textContent=ready
      ?`知识 ${h.rag.chunks} · 模式 ${modeLabel}`
      :(blocking.slice(0,2).join("；")||`模式 ${modeLabel}（${readinessLabels[readinessStatus]||readinessStatus}）`);
    // 这里只做冷启动兜底：用户已经在编辑某个任务（或还有未保存草稿）时不能替换上下文，
    // 否则 #save-job PATCH 的是另一个任务，会把这篇的标题/正文静默写进另一篇（R10-8）。
    if(!currentJob&&!jobDirty){const jobs=await api("/api/jobs"); currentJob=jobs[0]||null;}
  }catch(error){$("#top-status").textContent="系统检查失败";toast(error.message,true);}
}
async function loadProfile(){
  try{const p=await api("/api/profile");Object.entries(p).forEach(([k,v])=>{const el=$(`[name="${k}"]`);if(el)el.value=Array.isArray(v)?v.join("、"):v||"";});}catch(e){toast(e.message,true);}
}
$("#save-profile").addEventListener("click",async()=>{
  const payload=Object.fromEntries(new FormData($("#profile-form")).entries());
  payload.accounts=payload.accounts.split(/[、,，]/).map(x=>x.trim()).filter(Boolean);
  if(!payload.long_term_theme?.trim()||!payload.audience?.trim())return toast("请先填写核心主题和目标人群",true);
  try{await api("/api/profile",{method:"PUT",body:JSON.stringify(payload)});toast("经营简报已保存");}catch(e){toast(e.message,true);}
});
$("#suggest-profile").addEventListener("click",async()=>{
  const theme=$("[name='long_term_theme']").value.trim();
  const audience=$("[name='audience']").value.trim();
  if(!theme||!audience)return toast("请先填写核心主题和目标人群",true);
  $("#suggest-profile").disabled=true;$("#suggest-profile").textContent="智能补全中…";
  try{
    const result=await api("/api/profile/suggest",{method:"POST",body:JSON.stringify({long_term_theme:theme,audience:audience})});
    const fields={ninety_day_goal:result.ninety_day_goal,brand_voice:result.brand_voice,content_boundaries:result.content_boundaries};
    for(const[name,value]of Object.entries(fields)){
      const el=$(`[name="${name}"]`);
      if(el&&!el.value.trim()){el.value=value;el.classList.add("ai-suggested");}
    }
    toast(`已补全 ${result.knowledge_refs} 条知识参考`);
  }catch(e){toast(e.message,true);}
  finally{$("#suggest-profile").disabled=false;$("#suggest-profile").textContent="✨ 智能补全";}
});

$("#rag-search").addEventListener("click",async()=>{
  const query=$("#rag-query").value.trim();if(!query)return toast("请先输入检索问题",true);
  $("#rag-results").innerHTML='<article class="result-card muted">正在检索知识底盘…</article>';
  try{
    const d=await api("/api/rag/search",{method:"POST",body:JSON.stringify({query})});
    // 三个值都来自检索接口：下面只用 textContent 写入纯文本节点，内容不会被当成 HTML 解析，
    // 所以阶段名保留原始字符串——若再 escapeHtml，用户会看到 &lt;img…&gt; 这种双重转义的字符。
    // 两个计数先转 Number 再判断有限性，脏数据退化成占位符。
    const traceStage=String(d.stage??"未记录");
    const traceNodes=Number(d.trace?.title_nodes);
    const traceHits=Array.isArray(d.results)?d.results.length:0;
    // 不再用 innerHTML 拼接口数据：只重建一个 <i> 圆点 + 纯文本节点，
    // 阶段名和计数无论返回什么内容都不会被当成 HTML 解析。
    const traceLine=`阶段 ${traceStage} · 标题分支 ${Number.isFinite(traceNodes)?traceNodes:"—"} · 返回 ${traceHits} 条`;
    const trace=$("#rag-trace");
    if(trace){
      const dot=document.createElement("i");
      const text=document.createElement("span");
      text.textContent=traceLine;
      trace.replaceChildren(dot,text);
    }
    if(d.results.length>0){
      $("#rag-results").innerHTML=d.results.map(x=>`<article class="result-card"><div class="meta"><span class="tag">${escapeHtml(String(x.status??""))}</span><span>${x.title_path.map(escapeHtml).join(" / ")}</span></div><h3>${escapeHtml(x.title)}</h3><p>${escapeHtml(x.content.slice(0,420))}${x.content.length>420?"…":""}</p><div class="meta"><span>${escapeHtml(x.source.file)}</span><span>第 ${Number(x.source?.lines?.[0])||1}–${Number(x.source?.lines?.[1])||1} 行</span><span>RRF ${Number(x.score)||0}</span></div><button class="secondary-button rag-import-signal" data-chunk-id="${escapeAttr(x.chunk_id)}">加入信号</button></article>`).join("")
      +`<div class="rag-next-step"><span>检索完成，下一步：</span><button class="primary-button go" data-view="trends">基于此生成选题卡 <b>→</b></button><button class="secondary-button rag-import-all" id="rag-import-all">将全部结果加入信号</button></div>`;
      $$(".rag-import-signal").forEach(b=>b.addEventListener("click",async()=>{b.disabled=true;b.textContent="已加入";try{await api("/api/rag/import-signals",{method:"POST",body:JSON.stringify({chunk_ids:[b.dataset.chunkId]})});toast("已加入信号库");}catch(e){b.textContent="加入失败";toast(e.message,true);}}));
      $("#rag-import-all").addEventListener("click",async()=>{const ids=d.results.map(x=>x.chunk_id);$("#rag-import-all").disabled=true;$("#rag-import-all").textContent="正在导入…";try{const r=await api("/api/rag/import-signals",{method:"POST",body:JSON.stringify({chunk_ids:ids})});toast(`已导入 ${r.saved} 条信号`);$("#rag-import-all").textContent=`已导入 ${r.saved} 条`;}catch(e){toast(e.message,true);$("#rag-import-all").textContent="导入失败";}});
    }else{
      $("#rag-results").innerHTML='<article class="result-card muted">未找到相关结果。试试调整关键词，或先去信号采集获取更多数据。</article>';
    }
  }catch(e){$("#rag-results").innerHTML="";toast(e.message,true);}
});

$("#signal-sort").addEventListener("change",loadSignals);
$("#signal-display-limit").addEventListener("change",loadSignals);

function collectionTime(value){
  if(!value)return "—";
  const date=new Date(value);
  if(Number.isNaN(date.getTime()))return String(value).slice(0,16);
  return date.toLocaleString("zh-CN",{month:"2-digit",day:"2-digit",hour:"2-digit",minute:"2-digit"});
}
function collectionLabels(run){
  const labels=(run?.labels||[]).filter(Boolean);
  return labels.length?labels.join(" · "):(run?.is_manual?"手动证据":run?.target_value||"采集记录");
}
function currentCollectionRun(){
  return collectionRuns.find(run=>run.id===currentCollectionRunId)||null;
}
function renderCollectionRuns(){
  const el=$("#collection-run-list"); if(!el)return;
  if(!collectionRuns.length){
    el.innerHTML='<div class="result-card muted">还没有采集记录。填写上方条件，开始第一次采集。</div>';
    return;
  }
  // 后端新增 empty（0 条入库）/partial_success（部分成功）：未知枚举不直出英文。
  const statusLabels={completed:"完成",failed:"失败",running:"采集中",empty:"无结果（0 条）",partial_success:"部分成功"};
  const statusClass={completed:"ready",empty:"warning",partial_success:"warning",failed:"warning"};
  el.innerHTML=collectionRuns.map(run=>{
    const active=run.id===currentCollectionRunId;
    const status=statusLabels[run.status]||`未知状态（${run.status||"空"}）`;
    const error=run.error?`<small class="collection-error">${escapeHtml(run.error)}</small>`:"";
    return `<article class="collection-run${active?" is-active":""}">
      <button class="collection-run-main" data-select-run="${escapeAttr(run.id)}">
        <span class="status-chip ${statusClass[run.status]||""}">${escapeHtml(status)}</span>
        <span class="collection-run-copy"><strong>${escapeHtml(collectionLabels(run))}</strong><small>${collectionTime(run.started_at)} · ${Number(run.collected_count||0)} 条去重后${Number(run.raw_count||0)>Number(run.collected_count||0)?` / 原始 ${Number(run.raw_count)} 条`:""}</small>${error}</span>
      </button>
      <button class="text-button collection-run-delete" data-delete-run="${escapeAttr(run.id)}" type="button">删除</button>
    </article>`;
  }).join("");
}
function updateSignalFeedMeta(run,visibleCount=null){
  const title=$("#signal-feed-title"), meta=$("#signal-feed-meta");
  if(!run){
    if(title)title.textContent="本次采集内容";
    if(meta)meta.textContent="从上方选择一条采集记录，或开始新的采集。";
    return;
  }
  const raw=Number(run.raw_count||run.collected_count||0);
  if(title)title.textContent=visibleCount===null?`本次采集 · ${raw} 条`:`本次采集 · 去重后 ${visibleCount} 条`;
  const status=({failed:"采集失败",running:"采集中",empty:"本次没有取回内容",partial_success:"部分成功"})[run.status]||"采集完成";
  const dedupe=visibleCount!==null&&raw>visibleCount?` · 原始 ${raw} 条`:"";
  if(meta)meta.textContent=`${collectionLabels(run)} · ${collectionTime(run.started_at)} · ${status}${dedupe}${run.error?` · ${run.error}`:""}`;
}
async function loadCollectionRuns(preferredRunId=""){
  try{
    const data=await viewApi("/api/collection/runs?limit=30");
    collectionRuns=data.items||[];
    if(preferredRunId)currentCollectionRunId=preferredRunId;
    else if(!collectionRuns.some(run=>run.id===currentCollectionRunId))currentCollectionRunId=collectionRuns[0]?.id||"";
    renderCollectionRuns();
    await loadSignals();
  }catch(error){
    if(isViewCancelled(error))return;
    const el=$("#collection-run-list");
    // 采集记录失败也要有"错误卡 + 失败接口 + 重试"，不能只留一行裸红字。
    if(el)UI.state(el,{state:"error",path:error.path||"/api/collection/runs",step:"采集记录",error,retry:loadCollectionRuns});
    toast(error.message,true);
  }
}
$("#collection-run-list")?.addEventListener("click",async event=>{
  const select=event.target.closest("[data-select-run]");
  if(select){
    currentCollectionRunId=select.dataset.selectRun;
    renderCollectionRuns();
    await loadSignals();
    return;
  }
  const remove=event.target.closest("[data-delete-run]");
  if(!remove)return;
  const runId=remove.dataset.deleteRun;
  if(!window.confirm("删除这条采集记录？信号仍保留为历史证据引用，但不再出现在本次采集流。"))return;
  try{
    await api(`/api/collection/runs/${encodeURIComponent(runId)}`,{method:"DELETE"});
    if(currentCollectionRunId===runId)currentCollectionRunId="";
    toast("采集记录已删除");
    await loadCollectionRuns();
  }catch(error){toast(error.message,true);}
});
$("#collection-clear")?.addEventListener("click",async()=>{
  if(!collectionRuns.length)return toast("还没有采集记录");
  if(!window.confirm("清空全部采集记录？信号仍保留为历史证据引用，但不再显示在采集记录和本次采集流。"))return;
  try{
    const result=await api("/api/collection/runs",{method:"DELETE"});
    currentCollectionRunId="";
    toast(`已清空 ${result.deleted||0} 条采集记录`);
    await loadCollectionRuns();
  }catch(error){toast(error.message,true);}
});
$("#signal-collect").addEventListener("click",async()=>{
  const user=$("#signal-user").value.trim();
  const keyword=$("#signal-keyword").value.trim();
  const domain=$("#signal-domain").value.trim();
  if(!user&&!keyword&&!domain)return toast("至少填写用户、关键词、领域中的一项",true);
  const limit=Math.max(1,Math.min(100,Number($("#xhs-limit").value)||20));
  const button=$("#signal-collect"),status=$("#collection-status");
  if(button)button.disabled=true;
  if(button)button.textContent=`正在并列采集 ${limit} 条…`;
  if(status)status.textContent="采集中…";
  try{
    const data=await api("/api/xhs/collect",{method:"POST",body:JSON.stringify({
      user,keyword,domain,user_mode:$("#signal-user-mode").value,
      limit,sort:Number($("#xhs-sort").value)
    })});
    const run=data.run||{};
    const gotCount=Array.isArray(data.items)?data.items.length:0;
    const emptyRun=run.status==="empty"||gotCount===0;
    currentCollectionRunId=run.id||"";
    if(emptyRun){
      // 0 条不能当成功：明确写"没有取回内容"，给可执行的下一步，不引导去选题。
      if(status)status.textContent="本次没有取回内容";
      toast(`本次没有取回内容：${gotCount} 条，未入库（已记录原因${run.error?`：${run.error}`:""}）`,true);
      await loadCollectionRuns(currentCollectionRunId);
      const guide=document.createElement("div");
      guide.className="signal-next-step";
      guide.innerHTML='<span>这次没有取回可入库的内容，可以：</span><button type="button" class="secondary-button" data-empty-action="widen">放宽条件再采一次</button><button type="button" class="secondary-button" data-empty-action="login">检查登录状态</button>';
      guide.querySelector('[data-empty-action="widen"]')?.addEventListener("click",()=>{
        $("#xhs-limit")?.scrollIntoView({block:"center"});
        const limitEl=$("#xhs-limit");
        if(limitEl){limitEl.value=String(Math.min(100,Math.max(20,Number(limitEl.value)||20)));limitEl.focus();limitEl.select();}
        toast("已放宽每次采集条数，可直接再采一次");
      });
      guide.querySelector('[data-empty-action="login"]')?.addEventListener("click",()=>{
        $("#collection-account-select")?.scrollIntoView({block:"center"});
        $("#collection-account-select")?.focus();
        loadCookieStatus(); loadLoginAccounts();
        toast("已打开账号与登录状态检查");
      });
      $("#signal-list").prepend(guide);
      return;
    }
    if(status)status.textContent=run.status==="partial_success"?"部分成功":"采集完成";
    toast(`采集完成：去重后 ${gotCount} 条，新入库 ${data.saved||0} 条；图片视觉分析已在后台开始`);
    await loadCollectionRuns(currentCollectionRunId);
    if(gotCount){
      const hint=document.createElement("div");
      hint.className="signal-next-step";
      hint.innerHTML='<span>采集完成，下一步：</span><button class="primary-button go" data-view="trends">基于信号生成选题卡 <b>→</b></button><button class="secondary-button go" data-view="factory">看视觉学习总结 <b>→</b></button>';
      $("#signal-list").prepend(hint);
    }
  }catch(error){
    if(status)status.textContent="采集失败";
    toast(error.message,true);
    await loadCollectionRuns();
  }finally{
    if(button)button.disabled=false;
    if(button)button.innerHTML='开始并列采集 <b>→</b>';
  }
});
$("#manual-save").addEventListener("click",async()=>{
  const title=$("#manual-title").value.trim();if(!title)return toast("请填写标题或用户原话",true);
  try{
    const data=await api("/api/signals/import",{method:"POST",body:JSON.stringify({title,content:$("#manual-content").value,url:$("#manual-url").value})});
    $("#manual-title").value=$("#manual-content").value=$("#manual-url").value="";
    currentCollectionRunId=data.run?.id||"";
    toast("手动证据已保存为一条采集记录");
    await loadCollectionRuns(currentCollectionRunId);
  }catch(e){toast(e.message,true);}
});
async function loadSignals(){
  const requestId=++signalRequestId;
  const limit=Number($("#signal-display-limit").value);
  const sort=encodeURIComponent($("#signal-sort").value);
  const run=currentCollectionRun();
  updateSignalFeedMeta(run);
  if(!currentCollectionRunId){
    $("#signal-list").dataset.state="empty";
    $("#signal-list").innerHTML='<div class="empty-panel"><span>NO COLLECTION YET</span><h3>还没有本次采集</h3><p>先在上方填写用户、关键词或领域，开始一次采集。</p></div>';
    return;
  }
  $("#signal-list").dataset.state="loading";
  $("#signal-list").innerHTML='<article class="result-card muted">正在读取这次采集的信号…</article>';
  try{
    const items=await viewApi(`/api/signals?limit=${limit}&sort_by=${sort}&run_id=${encodeURIComponent(currentCollectionRunId)}`);
    if(requestId!==signalRequestId)return;
    updateSignalFeedMeta(run,items.length);
    const listHtml=items.map(x=>{
      const p=x.prediction;
      const quality=x.data_quality?.rate_label_ready?"已具备曝光分母":"缺少曝光分母";
      const matched=(x.matched_by||[]).map(tag=>({user:"用户",keyword:"关键词",domain:"领域"}[tag]||tag)).join(" / ");
      return `<article class="result-card signal-card">
        <div class="signal-main">
          <div class="meta"><span class="tag">${escapeHtml(x.source)}</span>${matched?`<span class="tag match-tag">${escapeHtml(matched)}</span>`:""}${Number(x.duplicate_count||1)>1?`<span class="tag dedupe-tag">已合并 ${Number(x.duplicate_count)} 条</span>`:""}<span>${escapeHtml(x.keyword||"手动证据")}</span><span>${escapeHtml(x.author||"")}</span></div>
          <h3>${escapeHtml(x.title)}</h3><p>${escapeHtml((x.content||"").slice(0,250))}</p>
          ${x.url?`<a href="${escapeAttr(x.url)}" target="_blank" rel="noreferrer">查看原始来源 ↗</a>`:""}
        </div>
        <div class="signal-analysis">
          <header><strong>${p?`${p.dominant_potential_label}排序分最高`:"等待分析"}</strong><span>${p?"排序分 · 未校准":"—"}</span></header>
          ${signalCountsHtml(x.metrics)}
          <div class="potential-row">${renderPotentialCells(p,true)}</div>
          <div class="signal-analysis-footer"><span>${p?`质量 ${Math.round(p.quality_score*100)} · 风险 ${p.risk_level}`:"尚无初评"}</span><span class="${quality==="缺少曝光分母"?"warning":""}">${quality}</span></div>
        </div>
      </article>`;
    }).join("");
    $("#signal-list").innerHTML=listHtml||'<div class="empty-panel"><span>NO SIGNALS IN THIS RUN</span><h3>这次采集没有结果</h3><p>换一个条件或放宽数量再试；记录仍保留在采集记录里。</p></div>';
    $("#signal-list").dataset.state=listHtml?"ok":"empty";
  }catch(e){
    // 切页导致的中断不算错误：静默返回，不要把上一视图刷成"加载失败"。
    if(isViewCancelled(e))return;
    if(requestId!==signalRequestId)return;
    // 不再把列表清空：保留四态错误卡，让用户看到失败接口、原因与重试。
    UI.state($("#signal-list"),{state:"error",path:`/api/signals?limit=${limit}&sort_by=${sort}&run_id=${encodeURIComponent(currentCollectionRunId)}`,step:"信号采集",error:e,retry:loadSignals});
    toast(e.message,true);
  }
}

$("#generate-topics").textContent=`按当前账号生成 ${TOPIC_GENERATE_LIMIT} 张选题卡`;
function topicStyleFocus(){
  const styleTheme=[$("#style-domain")?.value.trim(),$("#style-industry")?.value.trim()].filter(Boolean).join(" · ");
  return $("#topic-focus")?.value.trim()||styleTheme;
}
function setTopicProgress(message,percent,failed=false){
  const panel=$("#topic-progress"); if(!panel)return;
  panel.classList.remove("hidden");
  panel.classList.toggle("is-failed",!!failed);
  const value=Math.max(0,Math.min(100,Math.round(Number(percent)||0)));
  topicProgressVisual=value;
  $("#topic-progress-message").textContent=message||"";
  $("#topic-progress-percent").textContent=`${value}%`;
  $("#topic-progress-bar").style.width=`${value}%`;
}
function setTopicCreateProgress(message,percent,failed=false){
  const panel=$("#topic-create-progress"); if(!panel)return;
  panel.classList.remove("hidden");
  panel.classList.toggle("is-failed",!!failed);
  const value=Math.max(0,Math.min(100,Math.round(Number(percent)||0)));
  $("#topic-create-message").textContent=message||"";
  $("#topic-create-percent").textContent=`${value}%`;
  $("#topic-create-bar").style.width=`${value}%`;
}
async function pollTopicGeneration(){
  const taskId=topicGenerationTaskId;
  let percent=Math.max(2,topicProgressVisual);
  while(topicGenerationTaskId===taskId){
    let data;
    try{data=await api(`/api/topics/generate/${encodeURIComponent(taskId)}`);}
    catch(error){throw new Error(`读取生成进度失败：${error.message}`);}
    if(data.status==="completed"){
      setTopicProgress(data.message||"选题卡已生成",100);
      const elapsed=$("#topic-progress-elapsed");
      if(elapsed)elapsed.textContent=`${Math.round((Date.now()-topicGenerationStartedAt)/1000)}s`;
      await loadTopics(); await loadPlanner();
      const warning=(data.items||[]).find(item=>item.generation_warning)?.generation_warning;
      toast(warning?`已生成；${warning}`:`已按当前账号和本批采集线索生成 ${(data.items||[]).length} 张选题卡`,!!warning);
      setTimeout(()=>{if(!topicGenerationTaskId)$("#topic-progress")?.classList.add("hidden");},3500);
      return data;
    }
    if(data.status==="failed"){
      setTopicProgress(data.message||"选题生成失败",100,true);
      toast(data.message||"选题生成失败",true);
      return data;
    }
    percent=Math.max(percent,Number(data.progress)||0);
    if(percent<68)percent=Math.min(68,percent+1);
    setTopicProgress(data.message||"豆包正在生成选题…",percent);
    const elapsed=$("#topic-progress-elapsed");
    if(elapsed)elapsed.textContent=`${Math.round((Date.now()-topicGenerationStartedAt)/1000)}s`;
    await sleep(900);
  }
  return null;
}
async function startTopicGeneration({focus="",trigger="button",onDone=null}={}){
  if(topicGenerationTaskId){
    topicGenerationPending=true;
    toast("当前选题正在生成，完成后会按最新账号再生成一版",false);
    return null;
  }
  const button=$("#generate-topics");
  if(button){button.disabled=true;button.textContent="豆包正在生成…";}
  topicGenerationStartedAt=Date.now(); topicProgressVisual=2;
  setTopicProgress("正在把账号定位和本批采集线索交给豆包…",2);
  let succeeded=false;
  try{
    const started=await api("/api/topics/generate",{method:"POST",body:JSON.stringify({
      focus:focus||topicStyleFocus(),limit:TOPIC_GENERATE_LIMIT,
      target_metric:$("#topic-target")?.value||"save_rate",background:true
    })});
    topicGenerationTaskId=started.task_id;
    if(!topicGenerationTaskId)throw new Error("后台任务未返回 task_id");
    const result=await pollTopicGeneration();
    succeeded=result?.status==="completed";
    return result;
  }catch(error){
    setTopicProgress(`选题生成失败：${error.message}`,100,true);
    toast(error.message,true);
    return null;
  }finally{
    topicGenerationTaskId=null;
    if(button){button.disabled=false;button.textContent=`按当前账号生成 ${TOPIC_GENERATE_LIMIT} 张选题卡`;}
    if(onDone)onDone(succeeded);
    if(topicGenerationPending){
      topicGenerationPending=false;
      startTopicGeneration({trigger:"queued"});
    }
  }
}
$("#generate-topics").addEventListener("click",()=>startTopicGeneration());
$("#topic-target").addEventListener("change",loadTopics);
function topicCard(x,target){
  const score=Math.round((x.prediction?.predictions?.[target]?.potential_score||x.score/100)*100);
  return `<article class="topic-card" data-topic-id="${x.id}">
    <label class="topic-pick"><input type="checkbox" class="topic-check" value="${x.id}" aria-label="选择选题：${escapeAttr(x.title)}"><span>选择</span></label>
    <div class="score">${score}</div><span>${x.content_function} · ${x.status}</span>
    <h3>${escapeHtml(x.title)}</h3>
    <dl><dt>目标人群</dt><dd>${escapeHtml(x.audience)}</dd><dt>用户问题</dt><dd>${escapeHtml(x.user_problem)}</dd><dt>差异角度</dt><dd>${escapeHtml(x.angle)}</dd><dt>证据状态</dt><dd>${x.evidence_ids.length>=2?`${x.evidence_ids.length} 条平台/手动证据`:"自有经验待补充"} · ${x.knowledge_refs.length} 条知识引用</dd></dl>
    <div class="topic-potential">${renderPotentialCells(x.prediction,true)}</div>
  </article>`;
}
// 勾选状态按卡片 id 记住：切页回来重渲染后回填，避免选择静默丢失。
const topicSelection=new Set();
function updateTopicSelection(){
  const boxes=$$("#topic-list .topic-check");
  const checked=boxes.filter(box=>box.checked);
  topicSelection.clear();
  checked.forEach(box=>topicSelection.add(String(box.value)));
  const count=$("#topic-selected-count"), button=$("#topic-batch-create");
  if(count)count.textContent=`已选 ${checked.length} 张`;
  if(button)button.disabled=checked.length===0;
  const all=$("#topic-select-all"); if(all)all.checked=boxes.length>0&&checked.length===boxes.length;
  $$("#topic-list .topic-card").forEach(card=>card.classList.toggle("is-selected",!!card.querySelector(".topic-check")?.checked));
}
function restoreTopicSelection(){
  $$("#topic-list .topic-check").forEach(box=>{box.checked=topicSelection.has(String(box.value));});
  updateTopicSelection();
}
async function createSelectedTopics(){
  const ids=$$("#topic-list .topic-check:checked").map(box=>Number(box.value));
  if(!ids.length)return;
  // 建任务会切到新任务，先确认当前草稿是否要放弃，避免建完才发现正文被覆盖。
  if(!(await confirmDiscardJobDraft(null)))return;
  const button=$("#topic-batch-create"); if(button)button.disabled=true;
  const created=[]; const failed=[];
  setTopicCreateProgress(`正在创建 0/${ids.length} 个内容任务`,0);
  for(let index=0;index<ids.length;index+=1){
    const id=ids[index];
    setTopicCreateProgress(`正在创建第 ${index+1}/${ids.length} 个任务，先落模板初稿`,Math.round(index/ids.length*85));
    try{created.push(await api("/api/jobs",{method:"POST",body:JSON.stringify({topic_card_id:id,background:true})}));}
    catch(error){failed.push(error.message);}
  }
  if(button)button.disabled=false;
  if(created.length){
    setTopicCreateProgress(`已创建 ${created.length} 个任务，正在打开内容工厂`,100);
    currentJob=created[created.length-1];
    toast(`已创建 ${created.length} 个内容任务${failed.length?`，${failed.length} 个失败`:""}`);
    showView("factory"); renderJob(currentJob,{force:true}); pollJobDraft(currentJob.id);
    setTimeout(()=>$("#topic-create-progress")?.classList.add("hidden"),2500);
  }else{
    setTopicCreateProgress(`创建失败：${failed[0]||"未知错误"}`,100,true);
    toast(failed[0]||"创建任务失败",true);
    setTimeout(()=>$("#topic-create-progress")?.classList.add("hidden"),4000);
  }
}
function showJobDraftProgress(message,percent,startedAt=0,failed=false){
  const panel=$("#job-draft-progress"); if(!panel)return;
  panel.classList.remove("hidden");
  panel.classList.toggle("is-failed",!!failed);
  const value=Math.max(0,Math.min(100,Math.round(Number(percent)||0)));
  $("#job-draft-message").textContent=message||"";
  $("#job-draft-percent").textContent=`${value}%`;
  $("#job-draft-bar").style.width=`${value}%`;
  const elapsed=$("#job-draft-elapsed");
  if(elapsed&&startedAt)elapsed.textContent=`${Math.round((Date.now()-startedAt)/1000)}s`;
}
async function pollJobDraft(jobId){
  const token=++jobDraftPollToken;
  const startedAt=Date.now();
  let percent=0;
  while(token===jobDraftPollToken){
    let data;
    try{data=await api(`/api/jobs/${jobId}/draft-status`);}
    catch(error){$("#job-draft-progress")?.classList.add("hidden");return;}
    if(data.status==="queued"||data.status==="running"){
      percent=Math.max(percent,Number(data.progress)||0);
      if(percent<82)percent=Math.min(82,percent+1);
      showJobDraftProgress(data.message||"豆包正在补全初稿…",percent,startedAt);
      await sleep(900);
      continue;
    }
    if(data.status==="completed"){
      showJobDraftProgress(data.message||"豆包初稿已完成",100,startedAt);
      // R4-06：完成回调不能 force 覆盖用户编辑，只补全用户没改过的字段。
      let merged=false, keptLabels=[];
      if(currentJob?.id===jobId){
        try{
          const hasDraft=jobDirty;
          keptLabels=hasDraft?jobTouchedLabels():[];
          currentJob=await api(`/api/jobs/${jobId}`);
          renderJob(currentJob,{mergeDraft:hasDraft});
          merged=hasDraft;
          showJobDraftProgress(data.message||"豆包初稿已完成",100,startedAt);
        }catch(error){toast(error.message,true);}
      }
      if(merged&&keptLabels.length){
        console.info(`[draft] 初稿完成：已补全未编辑字段，保留用户输入 ${keptLabels.join("、")}`);
        toast(`豆包初稿已完成：已补全你还没编辑的字段，保留了你正在写的${keptLabels.join("、")}（点「保存新版本」才会落库）`);
      }else if(merged){
        console.info("[draft] 初稿完成：当前没有未保存编辑，已按服务端版本刷新");
        toast("豆包初稿已完成：当前没有未保存的修改，已用更完整的版本替换模板初稿");
      }else{
        toast("豆包初稿已完成：工厂已用更完整的版本替换模板初稿");
      }
      setTimeout(()=>{if(token===jobDraftPollToken)$("#job-draft-progress")?.classList.add("hidden");},3000);
      return;
    }
    if(data.status==="failed"){
      showJobDraftProgress(data.message||"豆包初稿失败，模板仍可编辑",100,startedAt,true);
      toast(data.message||"豆包初稿失败；模板初稿仍可编辑",true);
      setTimeout(()=>{if(token===jobDraftPollToken)$("#job-draft-progress")?.classList.add("hidden");},4500);
      return;
    }
    if(data.status==="skipped"){
      showJobDraftProgress(data.message||"已保留你的修改",100,startedAt);
      toast(data.message||"检测到你已修改正文，未覆盖你的版本");
      setTimeout(()=>{if(token===jobDraftPollToken)$("#job-draft-progress")?.classList.add("hidden");},3000);
      return;
    }
    $("#job-draft-progress")?.classList.add("hidden");
    return;
  }
}
async function loadTopics(){
  const target=$("#topic-target").value;
  const list=$("#topic-list");
  if(list){list.dataset.state="loading";}
  try{
    const items=await viewApi("/api/topics");
    items.sort((a,b)=>(b.prediction?.predictions?.[target]?.potential_score||0)-(a.prediction?.predictions?.[target]?.potential_score||0));
    if(list){list.dataset.state=items.length?"ok":"empty";}
    list.innerHTML=items.map(x=>topicCard(x,target)).join("")||'<div class="empty-panel"><span>选题池</span><h3>选题池还是空的</h3><p>经营简报越具体，生成的选题越贴近你的账号。还没有简报时，先花 3 分钟填 6 个问题。</p><button type="button" class="primary-button" data-go-profile>去填经营简报（6 问）</button></div>';
    restoreTopicSelection();
  }catch(e){
    if(isViewCancelled(e))return;
    UI.state(list,{state:"error",path:"/api/topics",step:"选题池",error:e,retry:loadTopics});
    toast(e.message,true);
  }
}
function initTopicsBatch(){
  const list=$("#topic-list"); if(!list)return;
  list.addEventListener("change",event=>{if(event.target.classList.contains("topic-check"))updateTopicSelection();});
  list.addEventListener("click",event=>{
    const card=event.target.closest(".topic-card"); if(!card)return;
    if(event.target.closest("input,label,a,button"))return;
    const box=card.querySelector(".topic-check"); if(box){box.checked=!box.checked; updateTopicSelection();}
  });
  $("#topic-select-all")?.addEventListener("change",event=>{
    $$("#topic-list .topic-check").forEach(box=>{box.checked=event.target.checked;});
    updateTopicSelection();
  });
  $("#topic-batch-clear")?.addEventListener("click",()=>{
    $$("#topic-list .topic-check").forEach(box=>{box.checked=false;});
    updateTopicSelection();
  });
  $("#topic-batch-create")?.addEventListener("click",createSelectedTopics);
}
let latestVisualLearning=null;
function visualLearningLabel(status){
  return ({none:"尚无数据",pending:"排队中",running:"分析中",completed:"已完成",blocked:"待修 Key",failed:"分析失败",skipped:"已跳过"})[status]||status||"未知";
}
function visualLearningHint(){
  if(!latestVisualLearning||!["completed","blocked"].includes(latestVisualLearning.status))return "";
  const summary=latestVisualLearning.summary||{};
  if(latestVisualLearning.analysis_mode!=="vlm"||!Number(latestVisualLearning.analyzed_count))return "";
  const learned=Number(latestVisualLearning.analyzed_count||summary.analyzed_count||0);
  return `已接入本批 ${learned} 张图片的视觉总结，生成时会自动参考。`;
}
async function loadVisualLearning(){
  const panel=$("#visual-learning"); if(!panel)return;
  try{
    const data=await viewApi("/api/visual-summary/latest");
    latestVisualLearning=data||null;
    renderVisualLearning(data);
    // 分析中的批次每 3 秒跟进一次；跑完就停，页面隐藏时由统一调度器自动暂停。
    if(["pending","running"].includes(data?.status))startPolling("visualLearning",loadVisualLearning,3000);
    else stopPolling("visualLearning");
  }catch(error){
    if(isViewCancelled(error))return;
    stopPolling("visualLearning");
    UI.state($("#visual-learning-body"),{state:"error",path:error.path||"/api/visual-summary/latest",step:"视觉学习",error,retry:loadVisualLearning});
    toast(`视觉学习加载失败：${error.message}`,true);
  }
}
function renderVisualLearning(data){
  const statusEl=$("#visual-learning-status"), titleEl=$("#visual-learning-title"),
    metaEl=$("#visual-learning-meta"), body=$("#visual-learning-body"),
    button=$("#visual-reanalyze");
  latestVisualLearning=data||null;
  const status=data?.status||"none";
  if(statusEl){
    statusEl.textContent=visualLearningLabel(status);
    statusEl.className=`status-chip ${status==="completed"?"ready":status==="blocked"||status==="failed"?"warning":""}`;
  }
  if(button)button.hidden=!data?.run_id||["pending","running"].includes(status);
  if(!data?.run_id){
    if(titleEl)titleEl.textContent="等待采集图片";
    if(metaEl)metaEl.textContent="采集完成后会自动分析本批图片，并把可借鉴的视觉结构带进配图生成。";
    if(body)body.innerHTML='<p class="muted">还没有视觉分析。先到信号采集完成一批带图片的内容。</p>';
    renderProviderState();
    return;
  }
  const summary=data.summary||{};
  const coverCount=Number(summary.cover_count||0);
  const analyzed=Number(data.analyzed_count||summary.analyzed_count||0);
  if(titleEl)titleEl.textContent=
    status==="running"||status==="pending"?"正在学习本批图片":
    status==="blocked"?"视觉分析被 Key 阻断":
    status==="failed"?"本批视觉分析失败":
    status==="completed"&&analyzed===0?"本批没有可分析图片":
    status==="completed"?`已学习 ${analyzed} 张图片`:"本批视觉学习";
  if(metaEl)metaEl.textContent=`采集批次 ${String(data.run_id||"").slice(0,8)} · 图片 ${coverCount||"—"} 张 · 模式 ${data.analysis_mode==="vlm"?"VLM 逐张分析":"标题规则兜底"}${data.model?` · ${data.model}`:""}${data.updated_at?` · ${collectionTime(data.updated_at)}`:""}`;
  if(status==="pending"||status==="running"){
    if(body)body.innerHTML=`<div class="visual-progress"><span></span><p>采集已完成，正在后台逐张分析图片并汇总共性；完成后这里会自动刷新。</p></div>`;
    renderProviderState();
    return;
  }
  const patterns=(summary.common_patterns||[]).map(x=>`<li>${escapeHtml(x)}</li>`).join("")||"<li>暂无足够图片形成共性</li>";
  const directions=(summary.recommended_directions||[]).map(x=>`<li>${escapeHtml(x)}</li>`).join("")||"<li>暂无明确可借鉴动作</li>";
  const notes=(summary.copy_notes||[]).map(x=>`<span>${escapeHtml(x)}</span>`).join("");
  const warnings=(summary.warnings||[]).map(x=>`<li>${escapeHtml(x)}</li>`).join("");
  const items=(summary.items||[]).slice(0,6).map(item=>{
    const fields=[["subject","主体"],["scene","场景"],["composition","构图"],["colors","配色"],["text_overlay","文字"],["borrowable","可借鉴"]]
      .filter(([key])=>item[key]).map(([key,label])=>`<span><b>${label}</b>${escapeHtml(item[key])}</span>`).join("");
    return `<article class="visual-item"><h4>${escapeHtml(item.title||"未命名图片")}</h4><div>${fields||`<span>${escapeHtml(item.notes||"暂无逐张结论")}</span>`}</div></article>`;
  }).join("");
  if(body)body.innerHTML=`
    ${data.error?`<p class="visual-alert">${data.error.split("；").filter(Boolean).map(escapeHtml).join("<br>")}</p>`:""}
    <div class="visual-kpis"><span><b>${analyzed}</b>已分析图片</span><span><b>${coverCount}</b>本批图片</span><span><b>${Number(data.item_count||0)}</b>去重后信号</span></div>
    <div class="visual-columns">
      <div><h4>${data.analysis_mode==="vlm"?"这批图片的共性":"本批内容的线索"}</h4><ul>${patterns}</ul></div>
      <div><h4>可以怎么借鉴</h4><ul>${directions}</ul></div>
    </div>
    ${notes?`<div class="visual-notes">${notes}</div>`:""}
    ${warnings?`<details class="visual-warnings"><summary>分析过程中的提醒</summary><ul>${warnings}</ul></details>`:""}
    ${items&&data.analysis_mode==="vlm"?`<details class="visual-items"><summary>逐张图片分析</summary><div>${items}</div></details>`:""}
  `;
  renderProviderState();
}
async function reanalyzeVisualLearning(){
  if(!latestVisualLearning?.run_id)return;
  const button=$("#visual-reanalyze"); if(button)button.disabled=true;
  try{
    const data=await api(`/api/collection/runs/${encodeURIComponent(latestVisualLearning.run_id)}/visual-analysis`,{method:"POST"});
    renderVisualLearning(data);
    toast("已重新开始分析本批图片");
    startPolling("visualLearning",loadVisualLearning,3000);
  }catch(error){toast(error.message,true);}
  finally{if(button)button.disabled=false;}
}
$("#visual-reanalyze")?.addEventListener("click",reanalyzeVisualLearning);
// 未保存编辑保护：编辑器里的标题/钩子/正文一旦改过，任何刷新都不得静默覆盖。
// 覆盖三处：同任务刷新（renderJob 守卫）、跨任务切换（discard-modal 二次确认）、
// 关页/刷新（beforeunload，仅在脏时挂载）。脏状态同时显示在编辑器顶部与保存按钮上。
let jobDirty=false, renderedJobId=null, jobEmptyHtml="";
let pendingJobSwitch=null;
// 细粒度记录「哪些字段是用户亲手改的」：初稿完成后只补全没改过的字段（R4-06）。
const jobDraftTouched=new Set();
const JOB_FIELD_LABELS={title:"标题",hook:"钩子",body:"正文"};
function jobTouchedLabels(){
  return Object.keys(JOB_FIELD_LABELS).filter(key=>jobDraftTouched.has(key)).map(key=>JOB_FIELD_LABELS[key]);
}
function jobBeforeUnload(event){
  event.preventDefault();
  event.returnValue="";
  return "";
}
function syncJobDirtyUi(){
  const flag=$("#job-dirty-flag");
  if(flag)flag.classList.toggle("hidden",!jobDirty);
  const save=$("#save-job");
  if(save){save.disabled=!jobDirty;save.setAttribute("aria-disabled",jobDirty?"false":"true");}
}
function markJobDirty(){
  if(!jobDirty){
    jobDirty=true;
    window.addEventListener("beforeunload",jobBeforeUnload);
  }
  const editor=$("#job-editor"); if(editor)editor.dataset.dirty="true";
  syncJobDirtyUi();
}
function clearJobDirty(){
  jobDirty=false;
  jobDraftTouched.clear();
  window.removeEventListener("beforeunload",jobBeforeUnload);
  const editor=$("#job-editor"); if(editor)delete editor.dataset.dirty;
  syncJobDirtyUi();
}
// 需要确认的场景：草稿属于当前渲染的任务，而目标任务不是它。同任务不打扰。
function jobDraftWouldBeLost(nextId){
  if(!jobDirty)return false;
  return renderedJobId===null||Number(renderedJobId)!==Number(nextId);
}
// 返回 Promise<boolean>：true = 可以继续切换（用户已明确放弃草稿）。
function confirmDiscardJobDraft(nextId){
  if(!jobDraftWouldBeLost(nextId))return Promise.resolve(true);
  if(pendingJobSwitch)return pendingJobSwitch.promise;
  const deferred={};
  deferred.promise=new Promise(resolve=>{deferred.resolve=resolve;});
  pendingJobSwitch=deferred;
  showModal("discard-modal");
  setTimeout(()=>$("#discard-cancel")?.focus(),0);
  return deferred.promise;
}
function settleJobDraftSwitch(discard){
  const pending=pendingJobSwitch;
  pendingJobSwitch=null;
  hideModal("discard-modal");
  if(discard)clearJobDirty();
  if(pending)pending.resolve(Boolean(discard));
}
$("#discard-cancel")?.addEventListener("click",()=>settleJobDraftSwitch(false));
$("#discard-confirm")?.addEventListener("click",()=>settleJobDraftSwitch(true));
$("#discard-modal")?.addEventListener("keydown",event=>{
  if(event.key==="Escape"&&pendingJobSwitch){event.stopPropagation();settleJobDraftSwitch(false);}
});
document.addEventListener("DOMContentLoaded",syncJobDirtyUi);
async function loadJobs(){
  const empty=$("#job-empty");
  if(empty&&!jobEmptyHtml&&empty.dataset.placeholder!=="error")jobEmptyHtml=empty.innerHTML;
  try{
    const jobs=await viewApi("/api/jobs");
    const kept=currentJob?jobs.find(job=>Number(job.id)===Number(currentJob.id)):null;
    const next=kept||jobs[0]||null;
    // 切任务前先确认：用户点「留下继续编辑」时，当前任务与草稿都保持不动。
    if(next&&!(await confirmDiscardJobDraft(next.id)))return;
    currentJob=next;
    if(currentJob){
      renderJob(currentJob);
    }else{
      if(empty){
        if(jobEmptyHtml&&empty.dataset.placeholder==="error"){empty.innerHTML=jobEmptyHtml;delete empty.dataset.placeholder;}
        empty.classList.remove("hidden");
      }
      $("#job-editor").classList.add("hidden");
    }
  }catch(e){
    // 接口失败不再伪装成空态：写出失败接口、原因与重试，且完全不碰编辑器里的未保存草稿。
    if(isViewCancelled(e))return;
    if(empty){
      empty.dataset.placeholder="error";
      empty.innerHTML=`<article class="result-card error"><div class="meta"><span class="tag">加载失败</span><span>任务列表</span><span>${escapeHtml(e.path||"/api/jobs")}</span></div><h3>任务列表读取失败</h3><p class="muted">${escapeHtml(e.detail||e.message)}</p><button type="button" class="text-button" data-job-retry>重试</button></article>`;
      empty.classList.remove("hidden");
      empty.querySelector("[data-job-retry]")?.addEventListener("click",loadJobs);
    }
    toast(e.message,true);
  }
}
function renderJob(job, options={}){
  const force=!!options.force;
  // mergeDraft：后台把任务补全了（初稿完成），但用户手里有未保存编辑时，
  // 只把「用户没碰过的字段」换成新值，已编辑字段保留用户输入，并且保留脏状态。
  const mergeDraft=!!options.mergeDraft;
  const sameJob=renderedJobId!==null&&Number(renderedJobId)===Number(job.id);
  if(sameJob&&jobDirty&&!force&&!mergeDraft)return false;
  // 跨任务且有未保存草稿：确认交给 loadJobs / 建任务入口（异步），这里绝不静默覆盖。
  if(!force&&!mergeDraft&&jobDraftWouldBeLost(job.id))return false;
  if(currentJob&&Number(currentJob.id)!==Number(job.id)){jobDraftPollToken+=1;currentImageSetPlan=null;renderImageSetPlan(null);}const vr=$("#vision-result");if(vr){vr.hidden=true;vr.innerHTML="";}$("#job-draft-progress")?.classList.add("hidden");selectedCoverUrl="";selectedAssetName="";$("#job-empty").classList.add("hidden");$("#job-editor").classList.remove("hidden");$("#job-id").textContent=`任务 #${job.id}`;$("#job-topic").textContent=job.topic_title;
  // 合并模式下，用户亲手改过的字段不写回服务端值（R4-06：轮询完成不再静默覆盖）。
  const keepUserField=mergeDraft&&jobDirty&&sameJob;
  const writeField=(selector,key,value)=>{if(keepUserField&&jobDraftTouched.has(key))return;const el=$(selector);if(el)el.value=value??"";};
  writeField("#job-title","title",job.selected_title);
  writeField("#job-hook","hook",job.selected_hook);
  writeField("#job-body","body",job.body);
  renderFactoryPrediction(job.prediction);schedulePrediction();renderPreview();loadFactoryImages();renderedJobId=Number(job.id);
  // 合并时用户还有没保存的内容：脏状态与「未保存」标记必须留着。
  if(!(keepUserField&&jobDirty))clearJobDirty();
}
function renderFactoryPrediction(prediction){
  if(!prediction)return;
  $("#prediction-headline").textContent=`当前更偏向${prediction.dominant_potential_label}排序分`;
  $("#prediction-confidence").textContent=percent(prediction.prediction_confidence,0);
  $("#factory-potential-grid").innerHTML=renderPotentialCells(prediction,false);
  $("#prediction-strengths").innerHTML=(prediction.top_positive_features||[]).map(x=>`<li>${escapeHtml(x.label)}</li>`).join("")||"<li>暂无稳定优势</li>";
  const actions=(prediction.top_negative_features||[]).map(x=>`<li>优先补强：${escapeHtml(x.label)}</li>`);
  if((prediction.missing_critical_features||[]).some(x=>["subject_salience","edge_density","color_entropy","text_area_ratio"].includes(x)))actions.push("<li>封面视觉尚未测量，当前区间已扩大</li>");
  $("#prediction-actions").innerHTML=actions.join("")||"<li>继续补充正文与视觉素材</li>";
  $("#prediction-disclaimer").textContent=prediction.disclaimer;
}
function schedulePrediction(){
  clearTimeout(predictionTimer);
  predictionTimer=setTimeout(refreshPrediction,450);
}
async function refreshPrediction(){
  if(!currentJob)return;
  const requestId=++predictionRequestId;
  try{
    const result=await api("/api/engagement/preview",{method:"POST",body:JSON.stringify({
      title:$("#job-title").value,hook:$("#job-hook").value,body:$("#job-body").value,
      platform:"xiaohongshu",content_format:"image_text",stage:"draft"
    })});
    if(requestId===predictionRequestId)renderFactoryPrediction(result.prediction);
  }catch(e){if(requestId===predictionRequestId)$("#prediction-headline").textContent="初评暂时不可用";}
}
[["#job-title","title"],["#job-hook","hook"],["#job-body","body"]].forEach(([selector,key])=>$(selector).addEventListener("input",()=>{jobDraftTouched.add(key);markJobDirty();schedulePrediction();}));
$("#save-job").addEventListener("click",async()=>{if(!currentJob)return;try{currentJob=await api(`/api/jobs/${currentJob.id}`,{method:"PATCH",body:JSON.stringify({selected_title:$("#job-title").value,selected_hook:$("#job-hook").value,body:$("#job-body").value,status:"drafting"})});renderFactoryPrediction(currentJob.prediction);clearJobDirty();toast("已保存新版本并更新规则初评");}catch(e){toast(e.message,true);}});
$("#go-publish-center")?.addEventListener("click",async()=>{
  if(!currentJob)return toast("请先创建或选择一篇内容",true);
  const id=currentJob.id;
  const button=$("#go-publish-center"); if(button)button.disabled=true;
  try{
    currentJob=await api(`/api/jobs/${id}`,{method:"PATCH",body:JSON.stringify({selected_title:$("#job-title").value,selected_hook:$("#job-hook").value,body:$("#job-body").value})});
    clearJobDirty();
    pendingPublishJobId=String(id);
    showView("publish");
  }catch(error){toast(error.message,true);}
  finally{if(button)button.disabled=false;}
});
$("#copy-packet").addEventListener("click",async()=>{if(!currentJob)return;await navigator.clipboard.writeText(JSON.stringify(currentJob.generation_packet,null,2));toast("Gemini 任务包已复制");});
function webModelStatusLabel(status){return({starting:"正在启动浏览器",opening:"正在打开模型网页",needs_login:"等待你完成登录",submitting:"正在提交任务",waiting_response:"正在等待完整回答",completed:"回答已回填",parse_failed:"回答解析失败",failed:"运行失败",timeout:"等待超时"})[status]||status;}
function renderWebModelRun(run){
  $("#web-model-status").textContent=webModelStatusLabel(run.status);
  $("#web-model-message").textContent=run.message||"";
  $("#web-model-light").className=run.terminal?(run.status==="completed"?"done":"failed"):"running";
  $("#run-web-model").disabled=!run.terminal;
}
function startWebModelPolling(){
  stopPolling("webModel");
  startPolling("webModel",async()=>{
    if(!currentWebModelRun)return;
    try{
      currentWebModelRun=await api(`/api/web-models/runs/${currentWebModelRun.id}`);
      renderWebModelRun(currentWebModelRun);
      if(currentWebModelRun.terminal){
        stopPolling("webModel");
        if(currentWebModelRun.status==="completed"){
          const jobs=await api("/api/jobs");
          currentJob=jobs.find(job=>job.id===currentJob.id)||currentJob;
          renderJob(currentJob,{force:true});
          toast("网页 AI 已完成并回填新版本");
        }else toast(currentWebModelRun.message,true);
      }
    }catch(e){stopPolling("webModel");$("#run-web-model").disabled=false;toast(e.message,true);}
  },2000);
}
$("#run-web-model").addEventListener("click",async()=>{
  if(!currentJob)return toast("请先创建内容任务",true);
  $("#run-web-model").disabled=true;
  try{
    currentWebModelRun=await api("/api/web-models/generate",{method:"POST",body:JSON.stringify({content_job_id:currentJob.id,provider:$("#web-model-provider").value})});
    renderWebModelRun(currentWebModelRun);
    startWebModelPolling();
    toast("网页模型浏览器正在启动");
  }catch(e){$("#run-web-model").disabled=false;toast(e.message,true);}
});

const PUBLISH_JOB_STATUS={drafting:"草稿",review:"待审",approved:"已通过",publish_ready:"可发布",published:"已发布",paused:"已暂停"};
function publishJobStatus(status){return PUBLISH_JOB_STATUS[status]||status||"未知";}
function publishJobById(id){return (publishWorkbench?.jobs||[]).find(job=>String(job.id)===String(id))||null;}
function publishShortModel(model){const value=String(model||"豆包");return value.split("/").pop()||value;}
function currentPublishForm(){return document.querySelector('input[name="publish-form"]:checked')?.value||"image_text";}
function goPublishStep(step){
  publishStep=Math.min(3,Math.max(1,Number(step)||1));
  $$("[data-publish-panel]").forEach(panel=>{panel.hidden=Number(panel.dataset.publishPanel)!==publishStep;});
  $$("#publish-step-nav [data-publish-step]").forEach(button=>{
    button.classList.toggle("is-active",Number(button.dataset.publishStep)===publishStep);
  });
  if(publishStep===3){renderPublishPreview();renderSession(currentPublishSession);}
}
function updatePublishFormHint(){
  const hint=$("#publish-run-hint");
  if(!hint)return;
  if(currentPublishSession?.terminal){
    hint.textContent="上一次会话已结束；下方选择的模式只影响下一次发布。";
    return;
  }
  const form=currentPublishForm();
  const mode=$("#publish-run-mode")?.value||"dry_run";
  if(form==="image_only"){
    hint.textContent=mode==="dry_run"
      ? "纯图演练：只上传图片并截图，标题和正文可以留空。"
      : "纯图正式发布：图片会直接发布，确认前仍可取消。";
    return;
  }
  hint.textContent=mode==="dry_run"
    ? "演练只会填表并截图，不会点发布；可随时取消。"
    : "正式发布会真正提交笔记；确认前仍可取消。";
}
function splitPublishTags(value){
  const seen=new Set();
  return String(value||"").split(/[,，\s]+/).map(tag=>tag.replace(/^#+/,"").trim()).filter(tag=>{
    if(!tag||seen.has(tag))return false;seen.add(tag);return true;
  }).slice(0,10);
}
function renderPublishChrome(){
  const channel=publishWorkbench?.channel||{};
  const chip=$("#publisher-status-chip");
  if(chip){
    const blockers=channel.blockers||[];
    chip.textContent=channel.ready?"浏览器就绪":`发布未就绪 · ${blockers.length} 项`;
    chip.title=channel.ready
      ?"浏览器、登录态和发布开关已就绪；账号确认和内容检查在下一步完成"
      :"请先处理发布通道的环境或登录问题";
    chip.className=`status-chip ${channel.ready?"ready":"warning"}`;
  }
  const modelChip=$("#publish-model-chip");
  if(modelChip)modelChip.textContent=`豆包 · ${publishShortModel(publishWorkbench?.copy?.model)}`;
}
function renderPublishJobs(){
  const list=$("#publish-job-list"),count=$("#publish-job-count");
  if(!list)return;
  const query=($("#publish-job-search")?.value||"").trim().toLowerCase();
  const publishable=(publishWorkbench?.jobs||[]).filter(job=>job.selectable);
  const filtered=query?publishable.filter(job=>`${job.title||""} ${(job.tags||[]).join(" ")}`.toLowerCase().includes(query)):publishable;
  const jobs=filtered.slice(0,6);
  // 从工厂带着任务跳进来时，任务可能不在最近 6 篇里；必须把它补进来，
  // 否则用户会看到“发布中心是空的/选了别的任务”。
  const wantedId=pendingPublishJobId||publishSelectedJobId;
  const wanted=wantedId?filtered.find(job=>String(job.id)===String(wantedId)):null;
  if(wanted&&!jobs.some(job=>String(job.id)===String(wanted.id))){
    jobs[jobs.length-1]=wanted;
  }
  if(count)count.textContent=filtered.length>6?`${filtered.length} 篇 · 显示最近 6 篇`:`${filtered.length} 篇`;
  if(!jobs.length){
    list.innerHTML='<div class="result-card muted"><span>还没有内容任务。</span><p>先到内容工厂创建一篇，或先去选题工作台挑一张选题卡，再回来发布。</p><div class="empty-actions"><button type="button" class="primary-button" data-view="factory">去内容工厂创建</button><button type="button" class="text-button" data-view="trends">先去选题</button></div></div>';
    return;
  }
  list.innerHTML=jobs.map(job=>{
    const selected=String(job.id)===String(publishSelectedJobId);
    const blocked=!job.can_publish;
    const cover=job.cover_url?`<img src="${escapeAttr(job.cover_url)}" alt="">`:'<span class="publish-job-thumb-empty">无封面</span>';
    return `<button type="button" class="publish-job-card${selected?" is-selected":""}${blocked?" is-blocked":""}" data-publish-job="${escapeAttr(job.id)}">
      <span class="publish-job-thumb">${cover}</span>
      <span class="publish-job-main"><strong>${escapeHtml(job.title||"未命名内容")}</strong><small>${escapeHtml(publishJobStatus(job.status))} · ${Number(job.image_count||0)} 张图 · ${Number(job.tags_count||0)} 个标签</small>${blocked?'<em>检查未通过，仍可先校对</em>':""}</span>
      <span class="publish-job-go">选择 →</span>
    </button>`;
  }).join("");
}
function renderPublishReadiness(){
  const wb=publishWorkbench;
  if(!wb)return;
  const job=publishJobById(publishSelectedJobId);
  const channel=wb.channel||{};
  const safety=wb.safety||{};
  const autoPublish=safety.auto_publish!==false;
  const account=wb.account||{};
  const quota=wb.quota||{};
  const slot=quota.slot||{};
  const budget=quota.budget||{};
  const blockers=[];
  (channel.blockers||[]).forEach(item=>blockers.push(item));
  const browserAccountConfirmed=!!currentPublishSession?.account_browser_confirmed;
  if(job){
    (job.blocking||[]).filter(item=>item.level==="BLOCK").forEach(item=>{
      blockers.push({code:item.key,title:"内容检查未通过",detail:item.detail,action:"回到第二步修改标题、正文或标签"});
    });
    if(!job.image_count)blockers.push({code:"no_images",title:"还没有配图",detail:"发布页需要至少一张图片，当前任务没有素材。",action:"到内容工厂生成或上传配图"});
  }
  const readiness=$("#publish-readiness");
  if(readiness){
    readiness.innerHTML=[
      `<span class="${channel.ready?"ok":"blocked"}">通道 ${channel.ready?"就绪":"未就绪"}</span>`,
      `<span class="${account.ready||browserAccountConfirmed?"ok":"pending"}">账号 ${account.ready?"已绑定":browserAccountConfirmed?"已确认":"待确认"}</span>`,
      `<span class="${slot.allowed!==false?"ok":"blocked"}">档位 ${slot.allowed===false?"受限":"可用"}</span>`,
      `<span class="${job?.can_publish?"ok":"blocked"}">内容 ${job?.can_publish?"通过":"待处理"}</span>`,
    ].join("");
  }
  const blockerEl=$("#publish-blockers");
  if(blockerEl){
    blockerEl.innerHTML=blockers.length
      ? blockers.map(item=>`<article class="result-card"><div class="meta"><span class="tag">${escapeHtml(item.code||"阻塞")}</span><strong>${escapeHtml(item.title||"未就绪")}</strong></div><p>${escapeHtml(item.detail||"")}</p>${item.action?`<p class="form-hint">${escapeHtml(item.action)}</p>`:""}</article>`).join("")
      : '<article class="result-card muted">通道和内容检查都通过，可以先演练或正式发布。</article>';
    if(job&&!Number(job.image_count)){
      blockerEl.insertAdjacentHTML("beforeend",'<button type="button" class="secondary-button" data-go-factory>回内容工厂配图</button>');
    }
  }
  const safetyEl=$("#publish-safety");
  if(safetyEl){
    safetyEl.classList.toggle("hidden",autoPublish);
    safetyEl.innerHTML=autoPublish?"":`<strong>安全模式</strong><p>${escapeHtml(safety.message||"自动发布已关闭，请下载人工发布包后由本人完成发布。")}</p>`;
  }
  const modeSelect=$("#publish-run-mode");
  const liveBlocked=!channel.ready||!autoPublish;
  if(modeSelect){
    const liveOption=modeSelect.querySelector('option[value="live"]');
    if(liveOption)liveOption.disabled=liveBlocked;
    if(liveBlocked&&modeSelect.value==="live")modeSelect.value="dry_run";
  }
  const packageButton=$("#download-publish-package");
  if(packageButton){
    packageButton.classList.toggle("hidden",!job||!Number(job.image_count||0));
    packageButton.disabled=!job||!Number(job.image_count||0);
  }
  const active=currentPublishSession&&!currentPublishSession.terminal;
  const prepare=$("#prepare-publish");
  if(prepare){
    prepare.disabled=!job||!job.selectable||!job.image_count||!!active;
    prepare.innerHTML=active?"浏览器会话进行中 <b>→</b>":(autoPublish?"打开浏览器并读取账号 <b>→</b>":"打开浏览器预览（不会发布）<b>→</b>");
  }
  if(!currentPublishSession||currentPublishSession.terminal)updatePublishFormHint();
  const summary=$("#publish-job-summary");
  if(summary)summary.innerHTML=job
    ? `<strong>任务 #${job.id} · ${escapeHtml(publishJobStatus(job.status))}</strong><br><span>${escapeHtml(job.title||"")}</span>`
    : "请先在内容工厂创建任务。";
}
function fillPublishEditor(job){
  if(!job)return;
  if($("#publish-edit-title"))$("#publish-edit-title").value=job.title||"";
  if($("#publish-edit-body"))$("#publish-edit-body").value=job.body||"";
  if($("#publish-edit-tags"))$("#publish-edit-tags").value=(job.tags||[]).join(", ");
  if($("#publish-preview-state"))$("#publish-preview-state").textContent=publishJobStatus(job.status);
  selectedCoverUrl=job.cover_url||"";
  renderPublishPreview();
  renderPublishIssues();
  if($("#asset-grid")&&!job.cover_url)$("#asset-grid").innerHTML="";
}
async function selectPublishJob(id){
  const job=publishJobById(id);
  if(!job)return;
  // 编辑中的草稿未保存时，先问一句再切换，避免把正文改到一半切任务就丢了。
  if(!(await confirmDiscardJobDraft(job.id)))return;
  publishSelectedJobId=String(job.id);
  currentJob={...job,selected_title:job.title,selected_hook:"",topic_title:job.title,tags:job.tags||[]};
  fillPublishEditor(job);
  if(currentPublishSession&&String(currentPublishSession.content_job_id)!==String(job.id)){
    currentPublishSession=null;stopPolling("publish");renderSession(null);
  }
  renderPublishJobs();
  renderPublishReadiness();
  loadAssets().catch(()=>{});
  document.dispatchEvent(new CustomEvent("jicreate:publish-job",{detail:{jobId:job.id}}));
}
async function loadPublishCenter(){
  stopPolling("publish");
  try{
    publishWorkbench=await viewApi("/api/publish/workbench");
    populateSavedAccounts(publishWorkbench?.saved_accounts, publishWorkbench?.default_publish_account_key);
    const modeSelect=$("#publish-run-mode");
    const autoPublish=publishWorkbench?.safety?.auto_publish!==false;
    if(modeSelect&&!publishRunModeTouched)modeSelect.value=autoPublish&&publishWorkbench?.channel?.ready?"live":"dry_run";
    renderPublishChrome();
    renderPublishJobs();
    const active=publishWorkbench.active_session;
    const jobs=publishWorkbench.jobs||[];
    const requested=pendingPublishJobId?jobs.find(job=>String(job.id)===String(pendingPublishJobId)):null;
    const first=jobs.find(job=>job.selectable);
    const initial=active?.content_job_id||requested?.id||publishSelectedJobId||first?.id;
    if(initial)selectPublishJob(initial);
    else{
      currentJob=null;publishSelectedJobId=null;
      if($("#publish-job-list"))$("#publish-job-list").innerHTML='<div class="result-card muted"><span>还没有内容任务。</span><p>先到内容工厂创建一篇，或先去选题工作台挑一张选题卡，再回来发布。</p><div class="empty-actions"><button type="button" class="primary-button" data-view="factory">去内容工厂创建</button><button type="button" class="text-button" data-view="trends">先去选题</button></div></div>';
      renderPublishReadiness();
    }
    if(active){
      currentPublishSession=active;
      renderSession(active);
      startPublishPolling();
    }else{
      renderSession(null);
    }
    renderPublishHistory(publishWorkbench.recent_sessions||[]);
    goPublishStep(active?3:(requested?2:(publishStep||1)));
    pendingPublishJobId=null;
  }catch(error){
    if(isViewCancelled(error))return;
    const list=$("#publish-job-list");
    if(list)UI.state(list,{state:"error",path:error.path||"/api/publish/workbench",step:"发布工作台",error,retry:loadPublishCenter});
    toast(error.message,true);
  }
}
function renderPolishResult(el,data,scope){
  if(!el)return;
  const original=data.original||{},suggestion=data.suggestion||{};
  const issues=Array.isArray(data.issues)?data.issues:[];
  el.classList.remove("hidden");
  el.innerHTML=`<div class="copy-polish-head"><strong>豆包建议</strong><span>${escapeHtml(publishShortModel(data.model))} · 不会自动覆盖</span></div>
    <div class="copy-polish-grid">
      <article><h4>现在</h4><p class="copy-polish-title">${escapeHtml(original.title||"")}</p><p>${escapeHtml((original.body||"").slice(0,240))}</p></article>
      <article><h4>建议</h4><p class="copy-polish-title">${escapeHtml(suggestion.title||"")}</p><p>${escapeHtml((suggestion.body||"").slice(0,240))}</p></article>
    </div>
    ${issues.length?`<ul class="copy-polish-issues">${issues.slice(0,6).map(item=>`<li>${escapeHtml(item)}</li>`).join("")}</ul>`:""}
    ${data.reason?`<p class="form-hint">${escapeHtml(data.reason)}</p>`:""}
    <div class="copy-polish-actions"><button type="button" class="btn btn-primary" data-polish-action="adopt">采用建议并保存</button><button type="button" class="btn" data-polish-action="close">先不用</button></div>`;
  el.querySelector('[data-polish-action="adopt"]')?.addEventListener("click",()=>adoptPolishSuggestion(scope));
  el.querySelector('[data-polish-action="close"]')?.addEventListener("click",()=>{publishPolishSuggestion=null;el.classList.add("hidden");});
  publishPolishSuggestion={scope,data};
}
async function requestPolish(scope){
  if(!currentJob)return toast("请先选择一篇内容",true);
  if(scope==="publish"&&currentPublishForm()==="image_only")return toast("纯图笔记不写标题正文，无需文案校对",true);
  const button=scope==="publish"?$("#publish-polish-copy"):$("#factory-polish-copy");
  const result=scope==="publish"?$("#publish-polish-result"):$("#factory-polish-result");
  const old=button?.textContent;
  let seconds=0;
  let timer=null;
  if(button){button.disabled=true;button.textContent="豆包改写中 0s…";}
  timer=setInterval(()=>{seconds+=1;if(button)button.textContent=`豆包改写中 ${seconds}s…`;},1000);
  try{
    const data=await api(`/api/jobs/${currentJob.id}/copy/polish`,{method:"POST",body:JSON.stringify({goal:"",preserve_facts:true})});
    renderPolishResult(result,data,scope);
    toast("豆包已给出建议，确认后才会覆盖");
  }catch(error){toast(error.message,true);}
  finally{clearInterval(timer);if(button){button.disabled=false;button.textContent=old;}}
}
// 保存失败的原因留在这里：调用方（如「同意修改」）需要把"只改了编辑框、没存到服务器"说清楚，
// 否则用户以为自己的修改已经生效，刷新后才发现丢失。
let lastPublishCopyError="";
async function savePublishCopy(silent=false,reload=true){
  lastPublishCopyError="";
  if(!currentJob){lastPublishCopyError="还没有选中内容任务";return false;}
  const draft=publishDraftValues();
  if(currentPublishForm()==="image_text"&&(!draft.title||!draft.body)){lastPublishCopyError="图文笔记的标题和正文不能为空";toast("图文笔记的标题和正文不能为空",true);return false;}
  try{
    const updated=await api(`/api/jobs/${currentJob.id}`,{method:"PATCH",body:JSON.stringify({selected_title:draft.title,body:draft.body,tags:draft.tags})});
    currentJob={...currentJob,...updated,selected_title:updated.selected_title??draft.title,body:updated.body??draft.body,tags:updated.tags??draft.tags};
    if(!silent)toast("文案已保存，发布检查会同步更新");
    if(reload)await loadPublishCenter();
    return true;
  }catch(error){lastPublishCopyError=error.message||"保存接口失败";toast(error.message,true);return false;}
}
const PUBLISH_CLAIM_RULES=[
  {token:"100%",replacement:"多数情况下",reason:"绝对化百分比容易被判定为承诺"},
  {token:"百分百",replacement:"多数情况下",reason:"绝对化表述容易被判定为承诺"},
  {token:"保证",replacement:"尽量",reason:"对结果作出保证属于绝对化承诺"},
  {token:"绝对",replacement:"通常",reason:"绝对化表述容易被判定为承诺"},
  {token:"唯一",replacement:"少见的",reason:"唯一性表述容易被判定为绝对化"},
  {token:"国家级",replacement:"有代表性的",reason:"资质类绝对化表述需要证明"},
  {token:"顶级",replacement:"有代表性的",reason:"顶级属于绝对化表述"},
  {token:"史上最",replacement:"少见的",reason:"史上最属于绝对化表述"},
  {token:"第一品牌",replacement:"有代表性的",reason:"第一品牌属于绝对化表述"},
  {token:"治疗",replacement:"",reason:"医疗功效表述属于平台高风险内容，建议删除"},
  {token:"治愈",replacement:"",reason:"医疗功效表述属于平台高风险内容，建议删除"},
  {token:"疗效",replacement:"",reason:"医疗功效表述属于平台高风险内容，建议删除"},
  {token:"药效",replacement:"",reason:"医疗功效表述属于平台高风险内容，建议删除"},
  {token:"消炎",replacement:"",reason:"医疗功效表述属于平台高风险内容，建议删除"},
  {token:"根治",replacement:"",reason:"医疗功效表述属于平台高风险内容，建议删除"},
];
const PUBLISH_SOURCE_MARKERS=["来源","数据来源","据","调研","样本"];
function collectPublishIssues(){
  const fields=[
    {key:"title",label:"标题",value:$("#publish-edit-title")?.value||""},
    {key:"body",label:"正文",value:$("#publish-edit-body")?.value||""},
  ];
  const allText=fields.map(field=>field.value).join("\n");
  const hasSource=PUBLISH_SOURCE_MARKERS.some(marker=>allText.includes(marker));
  const issues=[];
  fields.forEach(field=>{
    PUBLISH_CLAIM_RULES.forEach(rule=>{
      const pattern=new RegExp(rule.token.replace(/[.*+?^${}()|[\]\\]/g,"\\$&"),"gi");
      let match;
      while((match=pattern.exec(field.value))){
        issues.push({field:field.key,label:field.label,start:match.index,end:match.index+match[0].length,phrase:match[0],replacement:rule.replacement,reason:rule.reason});
        if(pattern.lastIndex===match.index)pattern.lastIndex+=1;
      }
    });
    if(!hasSource){
      const pattern=/\d{2,}(?:\.\d+)?\s*%/g;
      let match;
      while((match=pattern.exec(field.value))){
        const start=match.index,end=match.index+match[0].length;
        const covered=issues.some(item=>item.field===field.key&&item.start<end&&start<item.end);
        if(!covered)issues.push({field:field.key,label:field.label,start,end,phrase:match[0],replacement:"很多",reason:"具体百分比没有标注来源，容易被判定为未证实数据"});
        if(pattern.lastIndex===match.index)pattern.lastIndex+=1;
      }
    }
  });
  const fieldOrder={title:0,body:1};
  return issues.sort((a,b)=>a.field===b.field?a.start-b.start:(fieldOrder[a.field]??9)-(fieldOrder[b.field]??9));
}
function publishIssueContext(text,start,end){
  const before=text.slice(Math.max(0,start-14),start).replace(/\s+/g," ");
  const after=text.slice(end,end+14).replace(/\s+/g," ");
  return `${before?"…"+escapeHtml(before):""}<span class="claim-mark">${escapeHtml(text.slice(start,end))}</span>${after?escapeHtml(after)+"…":""}`;
}
function renderPublishIssues(){
  const el=$("#publish-issues");
  if(!el)return;
  if(currentPublishForm()==="image_only"){el.classList.add("hidden");el.innerHTML="";return;}
  const issues=collectPublishIssues();
  if(!issues.length){el.classList.add("hidden");el.innerHTML="";return;}
  const fields={title:$("#publish-edit-title")?.value||"",body:$("#publish-edit-body")?.value||""};
  el.classList.remove("hidden");
  el.innerHTML=`<div class="publish-issues-head"><strong>发布前问题定位 · ${issues.length} 处</strong><span>红色波浪线是会被平台拦截或降权的表述</span></div>${issues.map((issue,index)=>`<article class="publish-issue"><div><p class="publish-issue-location"><b>${issue.label}</b> ${publishIssueContext(fields[issue.field],issue.start,issue.end)}</p><p>${escapeHtml(issue.reason)}${issue.replacement?`，建议改成「${escapeHtml(issue.replacement)}」`:"，建议直接删除"}。</p></div><button type="button" class="secondary-button publish-issue-fix" data-publish-fix="${index}">同意修改</button></article>`).join("")}<div class="publish-issues-actions"><button type="button" class="primary-button" data-publish-fix-all>全部同意并修改</button></div>`;
  el.onclick=event=>{
    if(event.target.closest("[data-publish-fix-all]")){applyPublishIssues();return;}
    const button=event.target.closest("[data-publish-fix]");
    if(button)applyPublishIssues(Number(button.dataset.publishFix));
  };
}
async function applyPublishIssues(index=null){
  const issues=collectPublishIssues();
  const selected=index===null?issues:(issues[index]?[issues[index]]:[]);
  if(!selected.length)return;
  const fields={title:$("#publish-edit-title"),body:$("#publish-edit-body")};
  const grouped={};
  selected.forEach(issue=>{(grouped[issue.field]=grouped[issue.field]||[]).push(issue);});
  Object.entries(grouped).forEach(([key,items])=>{
    const input=fields[key];if(!input)return;
    let value=input.value;
    items.sort((a,b)=>b.start-a.start).forEach(issue=>{
      if(value.slice(issue.start,issue.start+issue.phrase.length)!==issue.phrase)return;
      value=value.slice(0,issue.start)+issue.replacement+value.slice(issue.start+issue.phrase.length);
    });
    input.value=value;
  });
  renderPublishPreview();
  renderPublishIssues();
  try{
    const saved=await savePublishCopy(true,false);
    if(!saved){
      // savePublishCopy 用返回值表示失败（校验未过/接口报错都已 toast），这里必须把
      // "改的只是本地编辑框"写到页面上，否则用户以为已经保存。
      const reason=lastPublishCopyError||"保存没有返回结果";
      const box=$("#publish-issues");
      if(box)box.insertAdjacentHTML("afterbegin",`<p class="form-hint" role="alert">修改已经写进编辑框，但没有保存到服务器（${escapeHtml(reason)}），刷新页面会丢失。请按提示处理后回到第一步重新保存。</p>`);
      toast(`按建议修改后没有保存成功：${reason}`,true);
      return;
    }
    if(!currentPublishSession||currentPublishSession.terminal){
      await loadPublishCenter();
    }
    toast(selected.length>1?`已按建议修改 ${selected.length} 处，发布检查已更新`:"已按建议修改，发布检查已更新");
  }catch(error){
    // 输入框已经被改过了：必须说清"没存到服务器"，否则用户以为改完了，刷新后改动消失。
    const box=$("#publish-issues");
    if(box)box.insertAdjacentHTML("afterbegin",`<p class="form-hint" role="alert">已按建议修改，但保存失败：${escapeHtml(error.message)}。内容还在页面上，请回到第一步再次保存。</p>`);
    toast(`按建议修改后保存失败：${error.message}`,true);
  }
}
async function adoptPolishSuggestion(scope){
  const state=publishPolishSuggestion;
  if(!state||state.scope!==scope)return toast("建议已失效，请重新校对",true);
  const suggestion=state.data?.suggestion||{};
  if(scope==="publish"){
    if($("#publish-edit-title"))$("#publish-edit-title").value=suggestion.title||"";
    if($("#publish-edit-body"))$("#publish-edit-body").value=suggestion.body||"";
    if($("#publish-edit-tags"))$("#publish-edit-tags").value=(suggestion.tags||[]).join(", ");
    currentJob={...currentJob,selected_title:suggestion.title||currentJob.selected_title,body:suggestion.body||currentJob.body,tags:suggestion.tags||currentJob.tags||[]};
    renderPublishPreview();
    await savePublishCopy(true);
    toast("已采用豆包建议并保存");
  }else{
    try{
      const updated=await api(`/api/jobs/${currentJob.id}`,{method:"PATCH",body:JSON.stringify({selected_title:suggestion.title,body:suggestion.body,tags:suggestion.tags||[]})});
      currentJob={...currentJob,...updated,selected_title:suggestion.title||currentJob.selected_title,body:suggestion.body||currentJob.body,tags:suggestion.tags||[]};
      if($("#job-title"))$("#job-title").value=currentJob.selected_title;
      if($("#job-body"))$("#job-body").value=currentJob.body;
      clearJobDirty();
      renderPreview();
      toast("已采用豆包建议并保存");
    }catch(error){toast(error.message,true);return;}
  }
  const el=scope==="publish"?$("#publish-polish-result"):$("#factory-polish-result");
  if(el){el.classList.remove("hidden");el.innerHTML='<article class="result-card muted">建议已采用并保存；可以继续校对或直接发布。</article>';}
  publishPolishSuggestion=null;
}
$("#publish-blockers")?.addEventListener("click",event=>{
  if(event.target.closest("[data-go-factory]"))showView("factory");
});
// 搜索框防抖：每敲一个字就全量重渲染列表会打断中文输入法候选，也会白跑 filter。
// 组合输入（中文候选阶段）期间不触发，组合结束后再按 180ms 防抖渲染。
let publishSearchTimer=null, publishSearchComposing=false;
function schedulePublishJobRender(){
  if(publishSearchComposing)return;
  clearTimeout(publishSearchTimer);
  publishSearchTimer=setTimeout(renderPublishJobs,180);
}
$("#publish-job-search")?.addEventListener("compositionstart",()=>{publishSearchComposing=true;});
$("#publish-job-search")?.addEventListener("compositionend",()=>{
  publishSearchComposing=false;
  schedulePublishJobRender();
});
$("#publish-job-search")?.addEventListener("input",schedulePublishJobRender);
$("#publish-job-list")?.addEventListener("click",event=>{
  const card=event.target.closest("[data-publish-job]");
  if(card){selectPublishJob(card.dataset.publishJob);goPublishStep(2);}
});
$("#publish-step-nav")?.addEventListener("click",event=>{
  const button=event.target.closest("[data-publish-step]");if(!button)return;
  const step=Number(button.dataset.publishStep);
  if(step===2&&!currentJob)return toast("先选一篇内容",true);
  if(step===3&&!currentJob)return toast("先选一篇内容",true);
  goPublishStep(step);
});
$("#publish-back-to-jobs")?.addEventListener("click",()=>goPublishStep(1));
$("#publish-back-to-edit")?.addEventListener("click",()=>goPublishStep(2));
$("#publish-next-to-final")?.addEventListener("click",async()=>{
  if(!currentJob)return toast("先选一篇内容",true);
  if(await savePublishCopy(true,false))goPublishStep(3);
});
$("#publish-run-mode")?.addEventListener("change",()=>{publishRunModeTouched=true;renderPublishReadiness();updatePublishFormHint();});
$$('input[name="publish-form"]').forEach(input=>input.addEventListener("change",()=>{renderPublishReadiness();renderPublishPreview();renderPublishIssues();updatePublishFormHint();}));
["#publish-edit-title","#publish-edit-body","#publish-edit-tags"].forEach(selector=>$(selector)?.addEventListener("input",()=>{renderPublishPreview();renderPublishIssues();}));
$("#save-publish-copy")?.addEventListener("click",()=>savePublishCopy(false));
$("#publish-polish-copy")?.addEventListener("click",()=>requestPolish("publish"));
$("#factory-polish-copy")?.addEventListener("click",()=>requestPolish("factory"));
async function loadAssets(){
  if(!currentJob)return;
  try{
    const data=await viewApi(`/api/jobs/${currentJob.id}/asset-summary`);
    const items=Array.isArray(data.items)?data.items:[];
    const selected=items.filter(item=>item.selected);
    const cover=selected.find(item=>item.is_cover)||selected[0];
    if(cover){selectedCoverUrl=cover.url;selectedAssetName=cover.name;}
    const grid=$("#asset-grid");
    if(grid)grid.innerHTML=selected.length
      ? `<p class="form-hint">已选 ${selected.length} 张，封面为第 1 张；排序/删除请在内容工厂的「素材清单」调整。</p><div class="asset-grid-inner">${selected.map(item=>`<figure class="asset-thumb${item.is_cover?" is-cover":""}"><img src="${escapeAttr(item.url)}" alt="${escapeAttr(item.name)}"><figcaption>${item.is_cover?"封面":escapeHtml(item.role||item.name)}</figcaption></figure>`).join("")}</div>`
      : '<div class="result-card muted">还没有选中的图片。先在内容工厂配图并选入发布包。</div>';
    renderPublishPreview();
  }catch(error){
    if(isViewCancelled(error))return;
    UI.state($("#asset-grid"),{state:"error",path:error.path||`/api/jobs/${currentJob?.id}/asset-summary`,step:"发布包素材",error,retry:loadAssets});
    toast(error.message,true);
  }
}
$("#publish-images").addEventListener("change",async event=>{
  if(!currentJob)return toast("请先创建内容任务",true);const files=[...event.target.files];if(!files.length)return;
  const form=new FormData();files.forEach(file=>form.append("files",file));
  try{await api(`/api/jobs/${currentJob.id}/assets`,{method:"POST",body:form});toast(`已保存 ${files.length} 张图片`);loadAssets();}catch(e){toast(e.message,true);}finally{event.target.value="";}
});
async function startPublishSession({fromPhone=false}={}){
  if(publishStarting)return null;
  if(!currentJob)return toast("请先选择一篇可发布内容",true);
  const mode=$("#publish-run-mode")?.value||"dry_run";
  const publishForm=currentPublishForm();
  if(fromPhone&&mode!=="live"){
    return toast("当前是演练模式，不会发布；要发布请先回第二步切到正式发布",true);
  }
  if(mode==="live"&&publishWorkbench?.safety?.auto_publish===false){
    return toast("已在安全模式：自动发布已关闭，请点结果卡里的「下载发布包」，按包内「发布说明.txt」由本人完成发布",true);
  }
  if(mode==="live"&&!publishWorkbench?.channel?.ready){
    return toast("发布通道还没就绪，先处理第二步提示的阻塞",true);
  }
  if(mode==="live"&&!Number(currentJob.image_count||0)){
    return toast("这篇内容还没有配图，先到内容工厂补齐",true);
  }
  if(mode==="live"){
    const issues=collectPublishIssues();
    if(issues.length){
      goPublishStep(2);
      renderPublishIssues();
      toast(`发现 ${issues.length} 处可能被拦截的表述，已在文案中标红，请同意修改后再发布`,true);
      return null;
    }
  }
  const saved=await savePublishCopy(true,false);
  if(!saved)return null;
  publishStarting=true;
  const button=$("#prepare-publish"),phone=$("#phone-publish");
  const phoneLabel=phone?.textContent||"直接发布到小红书 →";
  if(button)button.disabled=true;
  if(phone){phone.disabled=true;phone.textContent=mode==="dry_run"?"正在启动演练…":"正在启动发布…";}
  try{
    currentPublishSession=publishSessionPayload(await api("/api/publish/prepare",{method:"POST",body:JSON.stringify({content_job_id:currentJob.id,mode,publish_form:publishForm,browser_account_confirmation:mode==="live",account_key:$("#publish-saved-account")?.value||""})}));
    renderSession(currentPublishSession);goPublishStep(3);startPublishPolling();
    toast(mode==="dry_run"?"演练浏览器正在启动：只填表截图，不会发布":"正式发布浏览器正在启动；读取账号后先确认账号，再进入最终发布确认");
    return currentPublishSession;
  }catch(error){
    toast(error.message,true);
    if(phone){phone.textContent=phoneLabel;phone.disabled=false;}
    if(button)button.disabled=false;
    renderPublishReadiness();
    return null;
  }finally{publishStarting=false;}
}
$("#prepare-publish")?.addEventListener("click",()=>startPublishSession({fromPhone:false}));
// 发布结果卡的动作：重试/重新开始、查看诊断、去回填；安全模式与演练模式
// 额外出现「下载发布包」（主按钮）与「打开发布说明」。
$("#publish-outcome")?.addEventListener("click",async event=>{
  const button=event.target.closest("[data-publish-outcome]");
  if(!button)return;
  const action=button.dataset.publishOutcome;
  if(action==="retry"||action==="restart"){
    if(action==="retry"&&!publishStageRetryable(currentPublishSession)){
      toast("这次失败不能直接重试，请先按上面的说明核对平台",true);
      return;
    }
    button.disabled=true;
    const started=await startPublishSession({fromPhone:false});
    button.disabled=false;
    if(!started)toast("重试没有启动，请先处理上面提示的阻塞",true);
    return;
  }
  if(action==="diagnose"){
    toast("发布失败诊断在日志目录 data/logs/launch_errors/ 下，把最新一份文件发给维护者即可定位。");
    return;
  }
  if(action==="package"){
    downloadPublishPackage();
    return;
  }
  if(action==="guide"){
    // 不另造文档：说明内容就在发布包的「发布说明.txt」里，这里把入口递到眼前。
    // 展开态由 <details> 自己的 disclosure 语义表达，按钮上不再挂 aria-expanded，避免两处状态互相矛盾。
    const advanced=document.querySelector("details.publish-advanced");
    if(advanced)advanced.open=true;
    const button=$("#download-publish-package");
    if(button)button.scrollIntoView({block:"center"});
    toast("发布包里的「发布说明.txt」列了发布前核对 5 条：账号是目标账号 / 图片顺序与封面 01 / 标题不超过 20 字 / 正文标签话题 / 不含夸大承诺与绝对化用语。");
    return;
  }
  if(action==="recovery"){
    const advanced=document.querySelector("details.publish-advanced");
    if(advanced)advanced.open=true;
    if(typeof window.loadPublishRecovery==="function")window.loadPublishRecovery();
    const list=$("#recovery-list");
    if(list)list.scrollIntoView({block:"center"});
  }
});
$("#download-publish-package")?.addEventListener("click",()=>downloadPublishPackage());
function statusLabel(status){return({starting:"正在启动",opening_creator:"正在打开发布页",filling:"正在填写",waiting_login:"等待登录新账号",ready_for_confirmation:"等待人工确认",publishing:"正在发布",published:"发布成功",needs_login:"需要重新登录",failed:"发布准备失败",result_unknown:"发布结果待核对",cancelled:"会话已取消"})[status]||status;}
function publishSessionPayload(data){return data?.session||data;}
// 发布失败阶段 → 用户看得懂的中文名。后端写在 publish_sessions.error_stage
// （app/publish_runtime/**、app/services/publisher.py），前端只做展示，不擅自新增阶段。
const PUBLISH_STAGE_LABELS={
  open:"打开小红书发布页",
  prepare:"准备发布内容",
  upload:"上传图片",
  launch_browser:"启动浏览器",
  publish:"提交发布",
  verify:"核对发布结果",
  inject_account_cookies:"注入账号登录态",
  switch_account:"切换登录账号",
  creator_identity:"读取账号身份",
  submit_unavailable:"等待发布入口可用",
  publish_request_missing:"发布页缺少内容",
  publish_response:"发布接口返回异常",
  result_check:"核对发布结果",
  recovery:"回收已发布内容",
};
// 只有「还没点提交」的阶段才允许原地重试：提交之后的阶段重试有重复发布风险。
const PUBLISH_STAGE_RETRYABLE=new Set(["open","prepare","upload","launch_browser","creator_identity","inject_account_cookies","switch_account","submit_unavailable","publish_request_missing"]);
function publishStageLabel(stage){
  if(!stage)return "未记录阶段";
  return PUBLISH_STAGE_LABELS[stage]||`未知阶段（${stage}）`;
}
function publishStageRetryable(session){
  if(!session||session.status!=="failed")return false;
  return PUBLISH_STAGE_RETRYABLE.has(String(session.error_stage||""));
}
// 与 app/publish_runtime/launch.py 的 LAUNCH_* 常量同源：后台改了次数/时长，
// 这里必须同步；界面上「重试几次、等多久」一律从这一处取，不再硬编码。
// 注意 15 秒是「累计等待窗口」（实现里 waited 累加、remaining=profile_wait-waited），
// 不是每次尝试各等 15 秒，文案必须说「累计」。
const PUBLISH_LAUNCH_RETRY={
  // LAUNCH_ATTEMPTS=2、LAUNCH_BACKOFF_SECONDS=1.5
  other:{attempts:2,backoffSeconds:1.5},
  // LAUNCH_PROFILE_IN_USE_ATTEMPTS=3、LAUNCH_PROFILE_WAIT_SECONDS=15.0
  profile_in_use:{attempts:3,waitSeconds:15},
};
// 后端把 launch 失败归类写在动作日志 detail 里（app/publish_runtime/entry.py 的
// launch_browser_failed.detail.classification），会话行上没有这个字段；轮询会话
// 详情时缓存下来，渲染失败卡时直接用，不去靠猜。
let publishLaunchClass={sessionId:"",classification:""};
// 安全模式指路 toast 每个会话只提示一次，避免轮询把它刷成噪音。
let publishManualToast="";
function rememberPublishLaunchClassification(detail,sessionId){
  const sid=String(sessionId||"");
  if(!sid)return;
  const actions=Array.isArray(detail?.actions)?detail.actions:[];
  const failure=actions.filter(item=>item&&item.action==="launch_browser_failed").pop();
  const classification=String(failure?.detail?.classification||"");
  if(classification)publishLaunchClass={sessionId:sid,classification};
}
function publishLaunchClassification(session){
  const sid=String(session?.id||"");
  if(sid&&publishLaunchClass.sessionId===sid&&publishLaunchClass.classification)return publishLaunchClass.classification;
  // 兜底：两类 launch 失败的 failure_code 相同，只有 message 不同，按文案特征归类。
  const message=String(session?.message||"");
  return message.includes("占用浏览器配置")?"profile_in_use":"other";
}
function publishLaunchRetryHint(session){
  const classification=publishLaunchClassification(session);
  const retry=PUBLISH_LAUNCH_RETRY[classification]||PUBLISH_LAUNCH_RETRY.other;
  if(classification==="profile_in_use"){
    return `该账号有正在进行的发布会话占用浏览器配置：系统会累计最多等 ${retry.waitSeconds} 秒、最多重试 ${retry.attempts} 次。`;
  }
  return `浏览器被本机安全软件拦截时也可能出现这个阶段；系统已自动重试 ${retry.attempts} 次，每次间隔 ${retry.backoffSeconds} 秒。`;
}
// 安全模式/演练模式下自动发布不会发生，人工发布包就是唯一的下一步：
// 「下载发布包」放成第一视觉落点，「打开发布说明」给核对清单。
function publishManualActions(extra="",enabled=true){
  // 没有选中图片时发布包生成不了（后端 400），按钮保留但禁用，避免"看不见入口"。
  const disabled=enabled?"":' disabled title="这篇内容还没有选中的图片：先到素材管理里选图，再下载发布包"';
  // 禁用按钮不可聚焦、读屏也念不到 title，所以把"做什么/为什么点不了"同时写进 aria-label。
  const packageLabel=enabled
    ? "下载人工发布包：图片和文案打包下载，按包内发布说明由本人发布"
    : "下载人工发布包（当前不可用）：这篇内容还没有选中的图片，请先到素材管理选图";
  return `<button type="button" class="primary-button" data-publish-outcome="package" aria-label="${packageLabel}"${disabled}>下载发布包</button>`
    + '<button type="button" class="text-button" data-publish-outcome="guide" aria-label="打开发布说明：展开高级区并定位到发布包下载按钮" aria-controls="publish-advanced">打开发布说明</button>'
    + extra;
}
function downloadPublishPackage(){
  if(!currentJob)return toast("请先选择一篇内容",true);
  if(!Number(currentJob.image_count||0))return toast("这篇内容还没有图片，无法生成发布包",true);
  window.location.href=`/api/jobs/${encodeURIComponent(currentJob.id)}/publish-package`;
}
// 发布结果卡：四个终态各自说话，兜底分支不允许出现与结果矛盾的文案。
function renderPublishOutcome(session){
  const box=$("#publish-outcome");
  if(!box)return;
  const status=session&&session.status;
  const terminal=!!(session&&(session.terminal||["published","failed","cancelled","result_unknown"].includes(status)));
  if(!terminal){box.className="publish-outcome hidden";box.innerHTML="";return;}
  const stageRaw=String(session.error_stage||"");
  const failure=String(session.failure_code||"");
  const retryable=publishStageRetryable(session);
  // 安全模式/演练模式：自动发布不会发生，终态卡的第一落点必须是「下载发布包」。
  const safetyMode=publishWorkbench?.safety?.auto_publish===false;
  const dryRun=String(session.mode||"")==="dry_run";
  const manualOnly=safetyMode||dryRun;
  const packageReady=!!(currentJob&&Number(currentJob.image_count||0));
  const manualActions=manualOnly?publishManualActions("",packageReady):"";
  let tone="info",title="",body="",actions="";
  if(status==="published"){
    tone="ok";
    title="已发布";
    body="这篇已经提交到小红书。请在 24 小时、72 小时、7 天后回填真实数据，复盘才有样本。";
    actions='<button type="button" class="primary-button" data-publish-outcome="recovery">去回填发布结果</button>';
  }else if(status==="failed"){
    tone="error";
    title="发布失败";
    body=`失败阶段：${escapeHtml(publishStageLabel(stageRaw))}${failure?` · 代码 ${escapeHtml(failure)}`:""}。${retryable?"这次失败发生在提交之前，可以重试。":"这次失败可能发生在提交之后，先核对平台再决定是否重试。"}`;
    if(stageRaw==="launch_browser")body+=` ${publishLaunchRetryHint(session)}`;
    if(manualOnly){
      // 安全模式下「重试发布」不会再发出去，降为次级文字按钮，别抢主视觉。
      actions=publishManualActions(retryable?'<button type="button" class="text-button" data-publish-outcome="retry">重试发布</button>':"",packageReady)+'<button type="button" class="text-button" data-publish-outcome="diagnose">查看诊断</button>';
    }else{
      actions=`${retryable?'<button type="button" class="primary-button" data-publish-outcome="retry">重试发布</button>':""}<button type="button" class="text-button" data-publish-outcome="diagnose">查看诊断</button>`;
    }
  }else if(status==="cancelled"){
    tone="info";
    title="会话已取消";
    body="这次没有发布任何内容，也没有产生笔记。可以直接重新开始。";
    actions=manualActions
      ?`${manualActions}<button type="button" class="text-button" data-publish-outcome="restart">重新开始</button>`
      :'<button type="button" class="primary-button" data-publish-outcome="restart">重新开始</button>';
  }else{
    tone="warn";
    title="发布结果未知";
    body="提交后没能确认平台的返回结果。请到小红书后台人工核对；系统不会自动重试，避免重复发布。";
    actions='<button type="button" class="primary-button" data-publish-outcome="recovery">记录核对结果</button>';
  }
  if(manualOnly&&status!=="published"&&String(session.id||"")!==publishManualToast){
    publishManualToast=String(session.id||"");
    toast(safetyMode
      ?"已在安全模式：请点结果卡里的「下载发布包」，按包内「发布说明.txt」人工发布"
      :"本次是演练、没有真实发布：请点结果卡里的「下载发布包」，按包内「发布说明.txt」人工发布");
  }
  box.className=`publish-outcome ${tone}`;
  box.innerHTML=`<div class="publish-outcome-body"><b>${escapeHtml(title)}</b><p>${body}</p></div><div class="publish-outcome-actions">${actions}</div>`;
  // 结果卡里的动作按钮文案很短（重试/查看诊断），补一个"做完会发生什么"的读屏名。
  const outcomeLabels={package:"下载人工发布包",guide:"打开发布说明",retry:"重试发布：重新走一遍发布流程",diagnose:"查看诊断：日志目录 data/logs/launch_errors/",restart:"重新开始：重新发起一次发布会话",recovery:"打开回收区回填发布结果"};
  $$("#publish-outcome [data-publish-outcome]").forEach(btn=>{
    const action=btn.dataset.publishOutcome;
    if(outcomeLabels[action]&&!btn.getAttribute("aria-label"))btn.setAttribute("aria-label",outcomeLabels[action]);
  });
}
function populateSavedAccounts(items, defaultKey=""){
  const select=$("#publish-saved-account");
  if(!select)return;
  const current=select.value;
  const options=(items||[]).map(item=>{
    const name=escapeHtml(item.display_name||"未命名账号");
    const key=escapeAttr(item.key||"");
    return `<option value="${key}">${name}${item.cookie_count?` · ${item.cookie_count} 个 Cookie`:""}</option>`;
  });
  select.innerHTML='<option value="">当前浏览器账号</option>'+options.join("");
  if(current&&[...select.options].some(option=>option.value===current))select.value=current;
  else if(defaultKey&&[...select.options].some(option=>option.value===defaultKey))select.value=defaultKey;
}
function closeAccountModal(){ $("#account-modal")?.classList.add("hidden"); }
function openBrowserAccountPrompt(session=currentPublishSession){
  if(!session)return;
  const name=session.creator_name||"当前浏览器账号";
  accountPromptKey=`${session.id||""}:${name}`;
  if($("#account-modal-name"))$("#account-modal-name").textContent=name;
  if($("#account-modal-display"))$("#account-modal-display").textContent=name;
  const avatar=$("#account-modal-avatar");
  if(avatar){
    if(session.creator_avatar){avatar.src=session.creator_avatar;avatar.hidden=false;}
    else{avatar.hidden=true;avatar.removeAttribute("src");}
  }
  if($("#account-confirm"))$("#account-confirm").disabled=false;
  if($("#account-switch"))$("#account-switch").disabled=false;
  $("#account-modal")?.classList.remove("hidden");
}
function maybePromptBrowserAccount(session){
  if(!session||session.mode==="dry_run"||session.terminal||session.status!=="ready_for_confirmation")return;
  if(session.account_browser_confirmed||!session.creator_name)return;
  if(!$("#confirm-modal")?.classList.contains("hidden"))return;
  const key=`${session.id||""}:${session.creator_name}`;
  if(accountPromptKey===key)return;
  openBrowserAccountPrompt(session);
}
function openFinalPublishConfirm(){
  if(!currentPublishSession)return toast("请先启动浏览器并读取账号",true);
  if(currentPublishSession.mode==="dry_run")return toast("演练会话不会发布，核对截图即可",true);
  if(!currentPublishSession.creator_name)return toast("还没有读到当前登录账号，请重新打开浏览器",true);
  if(!currentPublishSession.account_browser_confirmed)return openBrowserAccountPrompt(currentPublishSession);
  if($("#confirm-check"))$("#confirm-check").checked=false;
  if($("#confirm-publish"))$("#confirm-publish").disabled=true;
  showModal("confirm-modal");
}
function renderSession(s){
  const state=$("#publish-session-state"),message=$("#publish-session-message"),light=$("#gate-light"),shot=$("#publish-session-shot");
  const finalState=$("#publish-final-state");
  const accountCard=$("#publish-account-card"),accountName=$("#publish-account-name"),accountState=$("#publish-account-state");
  const accountAvatar=$("#publish-account-avatar"),confirmRow=$("#publish-account-confirm-row"),confirmBox=$("#publish-account-confirm");
  const phoneButton=$("#phone-publish"),phoneHint=$("#phone-publish-hint");
  const clearShot=()=>{if(!shot)return;shot.classList.add("hidden");shot.removeAttribute("src");};
  const hidePhone=()=>{
    if(phoneButton){phoneButton.hidden=true;phoneButton.disabled=true;}
    if(phoneHint)phoneHint.textContent="";
  };
  const hideAccount=()=>{
    if(accountCard)accountCard.classList.add("hidden");
    if(confirmRow)confirmRow.classList.add("hidden");
    if(accountAvatar){accountAvatar.hidden=true;accountAvatar.removeAttribute("src");}
    if(accountName)accountName.textContent="—";
    if(accountState)accountState.textContent="启动浏览器后读取";
    if(confirmBox){confirmBox.checked=false;confirmBox.dataset.creator="";}
  };
  if(!s){
    renderPublishOutcome(null);
    if(state)state.textContent="尚未启动";
    if(message)message.textContent="选择内容并启动后，这里会显示进度。";
    if(finalState)finalState.textContent="待启动";
    if(light)light.className="gate-light";
    clearShot();hideAccount();closeAccountModal();
    const directReady=!!currentJob&&publishWorkbench?.safety?.auto_publish!==false&&($("#publish-run-mode")?.value||"dry_run")==="live"&&!!publishWorkbench?.channel?.ready&&Number(currentJob.image_count||0)>0;
    if(phoneButton){phoneButton.hidden=!directReady;phoneButton.disabled=!directReady;phoneButton.textContent="直接发布到小红书 →";}
    if(phoneHint){
      if(directReady)phoneHint.textContent="点击后自动启动浏览器读取账号；账号确认后仍会进入最终发布确认。";
      else if(!currentJob)phoneHint.textContent="先选一篇内容。";
      else if(($("#publish-run-mode")?.value||"dry_run")==="dry_run")phoneHint.textContent="当前是演练模式，不会发布；要发布请在第二步切到正式发布。";
      else if(!publishWorkbench?.channel?.ready)phoneHint.textContent="发布通道还没就绪，先处理第二步提示的阻塞。";
      else phoneHint.textContent="这篇内容还没有配图，先到内容工厂补齐。";
    }
    if($("#open-confirm")){$("#open-confirm").disabled=true;$("#open-confirm").hidden=true;}
    if($("#cancel-publish"))$("#cancel-publish").disabled=true;
    if($("#publish-final-hint"))$("#publish-final-hint").textContent="选好内容并启动浏览器后，这里会出现账号核对和演练截图。";
    if($("#publish-run-hint")&&!publishWorkbench?.channel)return;
    renderPublishReadiness();
    return;
  }
  const liveReady=s.mode==="live"&&s.status==="ready_for_confirmation"&&!s.terminal;
  if(state)state.textContent=`${statusLabel(s.status)}${s.mode==="dry_run"?" · 演练":""}`;
  if(finalState)finalState.textContent=`${statusLabel(s.status)}${s.mode==="dry_run"?" · 演练":""}`;
  if(phoneButton){
    phoneButton.hidden=!(s.mode==="live"&&!s.terminal);
    phoneButton.disabled=!liveReady;
    phoneButton.textContent=s.account_browser_confirmed?"确认并发布到小红书 →":"发布到小红书 →";
  }
  if(phoneHint){
    if(s.terminal){
      if(s.status==="published")phoneHint.textContent="已发布完成，不需要再点发布。";
      else if(s.status==="failed")phoneHint.textContent=publishStageRetryable(s)
        ?"这次没有发出去，可以按失败卡里的建议重试。"
        :"可能已经产生平台记录，先别重复发布；按失败卡核对平台状态。";
      else if(s.status==="cancelled")phoneHint.textContent="会话已取消，没有任何内容被发布。";
      else phoneHint.textContent="结果待人工核对，先别重复发布。";
    }
    else if(s.mode==="dry_run")phoneHint.textContent="演练模式不会出现发布按钮。";
    else if(s.status==="waiting_login")phoneHint.textContent="浏览器正在等待登录新账号，登录完成后会重新读取账号。";
    else if(liveReady&&s.account_browser_confirmed)phoneHint.textContent="账号已确认，点击后还会再弹一次最终确认。";
    else if(liveReady)phoneHint.textContent="先确认浏览器里的账号，再进入最终发布确认。";
    else phoneHint.textContent="浏览器正在准备发布页，完成后这里会出现发布按钮。";
  }
  if($("#open-confirm"))$("#open-confirm").hidden=!(liveReady&&s.account_browser_confirmed);
  if(message){
    message.textContent=s.message||"";
    if(s.screenshot_path&&s.status==="ready_for_confirmation")message.textContent=`${message.textContent}（已保存预览截图）`;
  }
  if(s.creator_name){
    if(accountCard)accountCard.classList.remove("hidden");
    if(confirmRow)confirmRow.classList.add("hidden");
    if(accountName)accountName.textContent=s.creator_name;
    if(accountState)accountState.textContent=s.account_browser_confirmed
      ?"浏览器账号已确认，登录状态已保存"
      :s.account_confirmed_at?"已确认发布到该账号":"请先确认是否发布到这个账号";
    if(accountAvatar&&s.creator_avatar){accountAvatar.src=s.creator_avatar;accountAvatar.hidden=false;}
    if(confirmBox){confirmBox.checked=false;confirmBox.dataset.creator="";}
    if($("#open-confirm"))$("#open-confirm").disabled=!(liveReady&&s.account_browser_confirmed);
  }else{
    hideAccount();
    if($("#open-confirm"))$("#open-confirm").disabled=true;
  }
  if(shot){
    if(s.screenshot_path&&s.status==="ready_for_confirmation"&&s.id){
      shot.src=`/api/publish/sessions/${encodeURIComponent(s.id)}/screenshot?t=${Date.now()}`;
      shot.classList.remove("hidden");
    }else{
      clearShot();
    }
  }
  if(light)light.className=`gate-light${s.status==="ready_for_confirmation"?" ready":s.status==="published"?" published":""}`;
  if($("#cancel-publish"))$("#cancel-publish").disabled=!!s.terminal;
  const hint=$("#publish-run-hint");
  if(hint){
    if(s.terminal){
      if(s.status==="published")hint.textContent="已发布：结果卡里的回填入口会带你到回收区。";
      else if(s.status==="failed")hint.textContent="这次没有发布成功，失败阶段与可重试性见下方结果卡。";
      else if(s.status==="cancelled")hint.textContent="会话已取消，未发布任何内容。";
      else hint.textContent="结果未知：请到小红书后台人工核对，系统不会自动重发。";
    }
    else if(s.mode==="dry_run"&&s.status==="ready_for_confirmation")hint.textContent="演练完成：已按正式页面填表并截图，未提交任何内容。";
    else if(s.mode!=="dry_run"&&s.status==="ready_for_confirmation")hint.textContent="已填好发布页，先确认浏览器账号，再点手机下方「发布到小红书」完成最终确认。";
    else if(s.status==="waiting_login")hint.textContent="已保存上一个账号的登录状态，请在弹出的浏览器里登录新账号；登录后会自动继续。";
    else if(s.status==="result_unknown")hint.textContent="结果未知：请到平台人工核对，系统不会自动重发。";
    else updatePublishFormHint();
  }
  const finalHint=$("#publish-final-hint");
  if(finalHint){
    if(s.terminal){
      if(s.status==="published")finalHint.textContent="已发布：24h / 72h / 7d 后到下方「回收」区回填真实数据。";
      else if(s.status==="failed")finalHint.textContent=publishStageRetryable(s)
        ?"发布没有完成，详情见上方失败卡；确认后点「重试发布」。"
        :"发布没有完成，这个阶段不建议自动重试；先按失败卡提示人工核对平台。";
      else if(s.status==="cancelled")finalHint.textContent="会话已取消，没有任何内容被发布。";
      else finalHint.textContent="结果未知：请到小红书后台核对，系统不会自动重试。";
    }
    else if(s.mode==="dry_run")finalHint.textContent="演练不会产生真实笔记；核对截图后点「取消会话」即可结束。";
    else if(s.status==="ready_for_confirmation")finalHint.textContent="发布按钮在手机预览下方；点击后先确认账号，再进入最终确认。";
    else if(s.status==="waiting_login")finalHint.textContent="浏览器等待登录新账号，登录完成后会自动重新填表。";
    else finalHint.textContent="正式提交前，系统会再弹一次确认。";
  }
  renderPublishOutcome(s);
  maybePromptBrowserAccount(s);
  renderPublishReadiness();
}
function startPublishPolling(){
  stopPolling("publish");
  startPolling("publish",async()=>{
    if(!currentPublishSession)return;
    try{
      const detail=await api(`/api/publish/sessions/${currentPublishSession.id}`);
      currentPublishSession=publishSessionPayload(detail);
      // 动作日志里有 launch 失败归类（detail.classification），会话行上没有；
      // 趁刚拿到 detail 缓存下来，失败卡才能按 classification 分支渲染。
      rememberPublishLaunchClassification(detail,currentPublishSession.id);
      renderSession(currentPublishSession);
      if(currentPublishSession.terminal){
        stopPolling("publish");
        const sessions=await api("/api/publish/sessions?limit=50").catch(()=>null);
        if(sessions)renderPublishHistory(sessions);
        await loadPublishCenter();
      }
    }catch(error){stopPolling("publish");renderPublishReadiness();}
  },2000);
}
function renderPublishHistory(items){
  const list=$("#publish-history");
  if(!list)return;
  list.innerHTML=(items||[]).map(x=>`<article class="result-card"><div class="meta"><span class="tag">${statusLabel(x.status)}</span><span>${x.mode==="dry_run"?"演练":"正式"}</span><span>会话 ${String(x.id||"").slice(0,10)}</span><span>${x.created_at?new Date(x.created_at).toLocaleString():""}</span></div><h3>内容任务 #${escapeHtml(x.content_job_id)}</h3><p>${escapeHtml(x.message||"")}</p><div class="meta"><span>${Array.isArray(x.image_paths)?`${x.image_paths.length} 张图片`:""}</span>${x.platform_url?`<a href="${escapeAttr(x.platform_url)}" target="_blank">查看平台页面 ↗</a>`:""}</div></article>`).join("")||'<article class="result-card muted">暂无发布会话。</article>';
}
$("#cancel-publish").addEventListener("click",async()=>{if(!currentPublishSession)return;try{currentPublishSession=publishSessionPayload(await api(`/api/publish/sessions/${currentPublishSession.id}/cancel`,{method:"POST"}));renderSession(currentPublishSession);toast("已发送取消指令");}catch(e){toast(e.message,true);}});
async function decideBrowserAccount(decision){
  if(!currentPublishSession)return;
  const yes=$("#account-confirm"),no=$("#account-switch");
  if(yes)yes.disabled=true;if(no)no.disabled=true;
  try{
    const data=await api(`/api/publish/sessions/${currentPublishSession.id}/account`,{method:"POST",body:JSON.stringify({decision,creator_name:currentPublishSession.creator_name||""})});
    currentPublishSession=publishSessionPayload(data);
    if(decision==="confirm"){
      currentPublishSession.account_browser_confirmed=true;
      closeAccountModal();
      renderSession(currentPublishSession);
      await sleep(120);
      openFinalPublishConfirm();
      startPublishPolling();
      toast("账号已确认，登录状态已保存");
    }else{
      accountPromptKey="";
      currentPublishSession.account_browser_confirmed=false;
      closeAccountModal();
      renderSession(currentPublishSession);
      startPublishPolling();
      toast("已保存当前账号，请在浏览器里登录新账号");
    }
  }catch(error){
    toast(error.message,true);
    if(yes)yes.disabled=false;if(no)no.disabled=false;
  }
}
$("#account-confirm")?.addEventListener("click",()=>decideBrowserAccount("confirm"));
$("#account-switch")?.addEventListener("click",()=>decideBrowserAccount("switch"));
$("#account-modal-close")?.addEventListener("click",()=>{
  if(currentPublishSession)accountPromptKey=`${currentPublishSession.id||""}:${currentPublishSession.creator_name||""}`;
  closeAccountModal();
  toast("已关闭账号确认；可点手机下方「发布到小红书」再次打开");
});
$("#phone-publish")?.addEventListener("click",async()=>{
  if(!currentPublishSession)return startPublishSession({fromPhone:true});
  if(!currentPublishSession.account_browser_confirmed)return openBrowserAccountPrompt(currentPublishSession);
  openFinalPublishConfirm();
});
$("#publish-account-confirm")?.addEventListener("change",()=>{
  if(!currentPublishSession||!$("#open-confirm"))return;
  const checked=$("#publish-account-confirm").checked;
  $("#open-confirm").disabled=!(checked&&currentPublishSession.account_browser_confirmed&&currentPublishSession.mode!=="dry_run"&&!currentPublishSession.terminal);
});
$("#open-confirm").addEventListener("click",openFinalPublishConfirm);
$("#close-confirm").addEventListener("click",()=>hideModal("confirm-modal"));
$("#confirm-check").addEventListener("change",event=>$("#confirm-publish").disabled=!event.target.checked);
$("#confirm-publish").addEventListener("click",async()=>{
  if(!currentPublishSession||!$("#confirm-check").checked)return;
  try{currentPublishSession=publishSessionPayload(await api(`/api/publish/sessions/${currentPublishSession.id}/confirm`,{method:"POST",body:JSON.stringify({confirmation:"CONFIRM_PUBLISH",creator_confirmed:true,creator_name:currentPublishSession.creator_name||""})}));hideModal("confirm-modal");renderSession(currentPublishSession);toast("已确认，正在执行真实发布");startPublishPolling();}
  catch(e){toast(e.message,true);}
});


// ---- 工作区配置 / 模型 API / 创作者 Cookie --------------------------------
let workspaceConfig=null;
function skipOnboarding(){
  // 仅保留自动化测试的显式旁路；不再允许用户通过 localStorage 跳过 Key 配置。
  return new URLSearchParams(location.search).get("skip_onboarding")==="1";
}
// 弹窗焦点管理：打开时记住触发元素、聚焦第一个可操作项并用 ui.js 的 trapFocus 困住 Tab；
// 关闭时解除陷阱并把焦点还给触发元素，键盘用户不会掉到页面顶部。
const modalFocus=new Map();
const MODAL_PANEL='[role="dialog"],.confirm-modal,.provider-modal,.account-modal,.onboarding-modal';
const MODAL_FOCUSABLE='a[href],button:not([disabled]),input:not([disabled]),select:not([disabled]),textarea:not([disabled]),[tabindex]:not([tabindex="-1"])';
function showModal(id){
  const el=$("#"+id); if(!el)return;
  if(!el.classList.contains("hidden"))return;
  const panel=el.querySelector(MODAL_PANEL)||el;
  const first=panel.querySelector(MODAL_FOCUSABLE)||panel;
  modalFocus.set(id,{source:document.activeElement instanceof HTMLElement?document.activeElement:null,release:typeof UI.trapFocus==="function"?UI.trapFocus(panel):null});
  el.classList.remove("hidden");
  if(first&&typeof first.focus==="function")first.focus();
}
function hideModal(id){
  const el=$("#"+id); if(!el)return;
  el.classList.add("hidden");
  const entry=modalFocus.get(id); if(!entry)return;
  modalFocus.delete(id);
  if(typeof entry.release==="function")entry.release();
  if(entry.source&&document.contains(entry.source)&&typeof entry.source.focus==="function")entry.source.focus();
}

function updateStyleContext(style={}){
  const el=$("#style-context"); if(!el)return;
  const parts=[style.domain,style.industry,style.audience,style.tone,style.visual_style].filter(Boolean);
  el.textContent=parts.length
    ? `当前生成依据：${parts.join(" · ")}。账号属性优先，经营简报只补充 90 天目标和内容边界。`
    : "选题卡与正文会以这里的账号属性为主；经营简报只补充 90 天目标和内容边界。";
}
function applyAccountStyle(style={}){
  const set=(id,value)=>{const el=$("#"+id);if(el)el.value=value||"";};
  set("style-domain",style.domain); set("style-industry",style.industry);
  set("style-audience",style.audience);
  const tone=$("#style-tone"); if(tone)tone.value=style.tone||"朋友式分享";
  const visual=$("#style-visual"); if(visual)visual.value=style.visual_style||"实拍质感";
  if(style.visual_style&&$("#image-style")&&!$("#image-style").value)$("#image-style").value=style.visual_style;
  const status=$("#style-status"); if(status)status.textContent=(style.domain||style.industry)?"已保存":"未保存";
  updateStyleContext(style);
}
function currentAccountStyle(){
  const accountId=ownerAccountsState.current||"default";
  const item=(ownerAccountsState.items||[]).find(entry=>entry.id===accountId);
  const style={...(item?.style||{})};
  if(accountId==="default"){
    const workspace=workspaceConfig?.account_style||{};
    for(const key of ["industry","domain","tone","visual_style","audience"]){
      if(!style[key])style[key]=workspace[key]||"";
    }
  }
  return style;
}
function applyCurrentAccountStyle(){
  if(!ownerAccountsState.current)return;
  applyAccountStyle(currentAccountStyle());
}
async function loadWorkspaceConfig(){
  try{
    workspaceConfig=await api("/api/workspace");
    applyAccountStyle(workspaceConfig.account_style||{});
    if(ownerAccountsState.current)applyCurrentAccountStyle();
    renderProviderState();
    return workspaceConfig;
  }catch(error){toast(error.message,true);return null;}
}
function providerConfigured(kind){
  if(workspaceConfig?.api_key_valid===false)return false;
  return !!(workspaceConfig?.providers?.[kind]?.configured ?? workspaceConfig?.configured ?? workspaceConfig?.api_key_set);
}
function renderProviderState(){
  const image=providerConfigured("image"), needsFix=workspaceConfig?.needs_key_fix;
  const state=$("#image-provider-state");
  if(state){state.textContent=needsFix?"Key 需重填":image?"已配置":"未配置";state.className=`status-chip${image?" ready":" warning"}`;}
  const hint=$("#image-hint");
  if(hint){
    const base=needsFix
      ?"当前保存的 Key 含有中文或空格，无法用于配图。请在「配置模型 API」里重新粘贴有效 Key。"
      :image
        ?"已配置配图模型。生成结果只写入本机任务目录；失败不会自动重试。"
        :"尚未配置配图模型。配置后可在这里生成；图片只落在本机任务目录。";
    const learning=visualLearningHint();
    hint.textContent=learning?`${base} ${learning}`:base;
    // 断头路补口：按钮被禁用、提示只说「未配置 Key」，却没有任何入口点进去配置。
    if(!image){
      const action=document.createElement("button");
      action.type="button";
      action.className="text-button";
      action.textContent=needsFix?"去重新粘贴 Key":"去配置配图模型";
      action.addEventListener("click",openProviderModal);
      hint.appendChild(document.createTextNode(" "));
      hint.appendChild(action);
    }
  }
  const button=$("#generate-images"); if(button)button.disabled=!image;
}
async function saveAccountStyle(){
  const accountId=ownerAccountsState.current||"default";
  const payload={account_style:{
    domain:$("#style-domain")?.value.trim()||"",
    industry:$("#style-industry")?.value.trim()||"",
    audience:$("#style-audience")?.value.trim()||"",
    tone:$("#style-tone")?.value||"",
    visual_style:$("#style-visual")?.value||"",
  }};
  const button=$("#save-style"), status=$("#style-status");
  if(button)button.disabled=true;
  try{
    await api(`/api/owner-accounts/${encodeURIComponent(accountId)}`,{method:"PATCH",body:JSON.stringify({style:payload.account_style})});
    if(accountId==="default"){
      workspaceConfig=await api("/api/workspace",{method:"PUT",body:JSON.stringify(payload)});
    }
    const item=(ownerAccountsState.items||[]).find(entry=>entry.id===accountId);
    if(item)item.style=payload.account_style;
    applyAccountStyle(payload.account_style);
    if(status)status.textContent="已保存";
    const canGenerate=!!(payload.account_style.domain||payload.account_style.industry||payload.account_style.audience);
    if(canGenerate){
      if(status)status.textContent="已保存，正在按新属性生成选题卡…";
      startTopicGeneration({trigger:"style",onDone:ok=>{if(status)status.textContent=ok?"已保存":"已保存，选题生成失败";}});
    }else{
      toast("账号风格已保存；补充领域后会按新属性生成第一版选题卡");
    }
  }catch(error){
    if(status)status.textContent="保存失败";
    toast(error.message,true);
  }finally{if(button)button.disabled=false;}
}
// --- 模型供应商配置：三类模型各自独立（合同见 docs/供应商配置设计.md §5） ---
const PROVIDER_KINDS=[
  {kind:"llm",label:"文案 LLM",desc:"生成标题、正文与标签",unavailable:"文案生成不可用"},
  {kind:"vlm",label:"图片理解 VLM",desc:"读图，检查结构与画面风险",unavailable:"图片理解不可用"},
  {kind:"image",label:"配图生成",desc:"按分镜生成小红书配图",unavailable:"配图生成不可用"},
];
const PROVIDER_CUSTOM_PRESET="custom";
const PROVIDER_CUSTOM_MODEL="__custom__";
// 测试连接的 code → 中文（code 分类见合同 §5.3；message 里通常带 HTTP 状态码）。
const PROVIDER_TEST_TEXT={auth:"密钥无效",model:"模型不可用",base_url:"接口地址连不上",rate_limit:"请求过于频繁",timeout:"连接超时",http:"服务返回错误",unsupported_protocol:"该协议暂未支持"};
let providerDrafts=null;
let providerPanelBusy=false;
// "kind@预设id" 集合：这个预设下的 Key 还没测试通过。换了服务商但沿用旧 Key 时卡片降级为「待验证」，
// 直到点过「测试连接」且连通为止（R18 诚实性修正，不是错误态，所以用 muted 色）。
const providerPendingVerify=new Set();
function providerKindSpec(kind){
  return PROVIDER_KINDS.find(item=>item.kind===kind)||{kind,label:kind,desc:"",unavailable:`${kind} 不可用`};
}
function providerCatalog(){return workspaceConfig?.catalog||null;}
function providerCatalogReady(){
  const catalog=providerCatalog();
  if(!catalog)return false;
  return PROVIDER_KINDS.every(spec=>Array.isArray(catalog[spec.kind]?.presets)&&catalog[spec.kind].presets.length>0);
}
function providerPresets(kind){return providerCatalog()?.[kind]?.presets||[];}
function providerPresetEntry(kind,presetId){return providerPresets(kind).find(item=>item.id===presetId)||null;}
function providerSaved(kind){return workspaceConfig?.providers?.[kind]||{};}
function providerField(kind,name){return document.getElementById(`provider-${name}-${kind}`);}
function providerDraft(kind){
  if(!providerDrafts)providerDrafts={};
  if(providerDrafts[kind])return providerDrafts[kind];
  const saved=providerSaved(kind), presets=providerPresets(kind);
  const presetId=saved.preset||presets[0]?.id||PROVIDER_CUSTOM_PRESET;
  const models=(providerPresetEntry(kind,presetId)||{}).models||[];
  const supported=Boolean(saved.model)&&models.includes(saved.model);
  const draft={
    preset:presetId,
    // 已保存的模型不在预设清单里（例如自定义网关）时，落到「其它（手动输入）」并回填。
    model:supported?saved.model:(saved.model?PROVIDER_CUSTOM_MODEL:(models[0]||PROVIDER_CUSTOM_MODEL)),
    customModel:supported?"":(saved.model||""),
    baseUrl:saved.base_url||"",
  };
  providerDrafts[kind]=draft;
  return draft;
}
function providerKeyReady(kind){
  const saved=providerSaved(kind);
  return Boolean(saved.key_set)||saved.key_source==="managed";
}
// 服务端认为还没配好的类目数（没有可用 Key 也算）。保存后按真实状态说话，避免"提示已保存、卡片仍显示未配置"。
function providerMissingKeyCount(){
  return PROVIDER_KINDS.filter(spec=>!(Boolean(providerSaved(spec.kind).configured)&&providerKeyReady(spec.kind))).length;
}
// 保存前的 preset 与这次选的 preset 不同、且用户没填新 Key：Key 仍属于上一个服务商，必须重测。
function providerPresetChangedWithoutKey(kind,payload){
  const savedPreset=String(providerSaved(kind).preset||"");
  if(!savedPreset)return false;
  if(String(payload?.api_key||"").trim())return false;
  return savedPreset!==String(providerDraft(kind).preset||"");
}
function providerMarkPending(kind){
  // 按「kind@当前选择的预设」记账：只有这个预设下的 Key 才算"待验证"。
  providerPendingVerify.add(providerPendingKey(kind));
}
function providerClearPending(kind){
  const prefix=`${kind}@`;
  Array.from(providerPendingVerify).forEach(item=>{if(item.indexOf(prefix)===0)providerPendingVerify.delete(item);});
}
function providerPendingKey(kind){return `${kind}@${String(providerDraft(kind).preset||"")}`;}
// 换回已保存的预设、或放弃这次切换后，draft 的预设会变回去，记录自然不命中，
// 所以提示不用额外清理就会消失，也不会在重开面板后误报。
function providerIsPending(kind){return providerPendingVerify.has(providerPendingKey(kind));}
function paintProviderStatus(kind){
  const status=providerField(kind,"status");
  if(!status)return;
  const spec=providerKindSpec(kind);
  const configured=Boolean(providerSaved(kind).configured)||providerConfigured(kind);
  if(providerIsPending(kind)){
    // 不是错误：Key 只是还没在当前服务商上验证过，所以用 muted 的「待验证」而不是红色。
    status.textContent="待验证";
    status.className="status-chip pending";
    status.title="服务商已更换，Key 沿用上一个服务商，点「测试连接」确认可用";
  }else{
    status.textContent=configured?"已配置":`未配置（${spec.unavailable}）`;
    status.className=`status-chip${configured?" ready":" warning"}`;
    status.title=configured?"":`没有可用的${spec.label}配置：${spec.unavailable}`;
  }
  const goto=document.querySelector(`#provider-card-${kind} [data-provider-goto]`);
  if(goto)goto.classList.toggle("hidden",configured);
}
function paintProviderVerifyHint(kind){
  const hint=document.getElementById(`provider-verify-${kind}`);
  if(!hint)return;
  const pending=providerIsPending(kind);
  hint.classList.toggle("hidden",!pending);
  if(!pending)return;
  // 平台托管的 Key 不是"沿用上一个服务商"的，措辞要分开，别让用户以为自己的 Key 被别人用了。
  hint.textContent=providerSaved(kind).key_source==="managed"
    ?"待验证：服务商已更换，平台托管的 Key 还没有在新服务商上验证，请点「测试连接」确认"
    :"待验证：服务商已更换，Key 沿用上一个服务商，请点「测试连接」确认";
}
function paintProviderBadge(kind,tone,text){
  const badge=providerField(kind,"test-badge");
  if(!badge)return;
  badge.className=`provider-badge${tone?` ${tone}`:""}`;
  badge.textContent=text||"";
  const isError=tone==="error";
  badge.setAttribute("role",isError?"alert":"status");
  badge.setAttribute("aria-live",isError?"assertive":"polite");
}
function paintProviderSavedTest(kind){
  const last=providerSaved(kind).last_test;
  if(!last||typeof last!=="object"){paintProviderBadge(kind,"","");return;}
  if(last.ok){
    const latency=Number(last.latency_ms);
    paintProviderBadge(kind,"ok",`✓ 上次测试已连通${Number.isFinite(latency)?` ${Math.round(latency)}ms`:""}`);
  }else{
    paintProviderBadge(kind,"error",`✗ ${providerTestText(last)}`);
  }
}
function providerTestText(data){
  const code=String(data?.code||"");
  const message=String(data?.message||"");
  const httpStatus=message.match(/HTTP\s*(\d{3})/i);
  const base=PROVIDER_TEST_TEXT[code]||"测试失败";
  if(code==="auth")return `密钥无效（HTTP ${httpStatus?httpStatus[1]:"401"}）`;
  if(httpStatus)return `${base}（HTTP ${httpStatus[1]}）`;
  return message?`${base}：${message}`:base;
}
function providerTestFailureText(error){
  if(error?.name==="AbortError"&&error?.cancelled)return "请求已取消，请重试";
  if(error?.status===404)return "后端未就绪：测试连接接口还没上线（HTTP 404），先把面板改好，等后端上线再测";
  if(!error?.status)return `网络错误或超时：${error?.detail||error?.message||"未知原因"}`;
  return `HTTP ${error.status}：${error.detail||error.message||"服务返回错误"}`;
}
function buildProviderCard(spec){
  const kind=spec.kind;
  const card=document.createElement("article");
  card.className="provider-card";
  card.id=`provider-card-${kind}`;
  const head=document.createElement("header");
  const titleWrap=document.createElement("div");
  const title=document.createElement("strong"); title.textContent=spec.label;
  const desc=document.createElement("small"); desc.textContent=spec.desc;
  titleWrap.append(title,desc);
  const status=document.createElement("span");
  status.className="status-chip warning"; status.id=`provider-status-${kind}`;
  const statusWrap=document.createElement("div"); statusWrap.className="provider-status-wrap";
  const goto=document.createElement("button");
  goto.type="button"; goto.className="text-button provider-goto";
  goto.dataset.providerGoto=kind; goto.textContent="去配置";
  goto.setAttribute("aria-label",`去配置${spec.label}`);
  statusWrap.append(status,goto);
  head.append(titleWrap,statusWrap);
  const body=document.createElement("div"); body.className="provider-card-body";
  body.append(
    providerLabel(`provider-preset-${kind}`,"服务商",providerSelect(`provider-preset-${kind}`,`providerPreset`,kind)),
    providerLabel(`provider-base-url-${kind}`,"接口地址",providerInput(`provider-base-url-${kind}`,`providerBase`,kind,{placeholder:"https://your-gateway/v1"}),`provider-base-field-${kind}`,"hidden"),
    providerInsecureRow(kind),
    providerLabel(`provider-model-${kind}`,"模型",providerSelect(`provider-model-${kind}`,`providerModel`,kind)),
    providerLabel(`provider-model-custom-${kind}`,"模型名称",providerInput(`provider-model-custom-${kind}`,"providerModelCustom",kind,{placeholder:"例如 deepseek-chat"}),`provider-model-custom-field-${kind}`,"hidden"),
    providerKeyRow(kind),
  );
  const verify=document.createElement("p");
  verify.className="provider-verify-hint hidden"; verify.id=`provider-verify-${kind}`;
  verify.setAttribute("role","status");
  verify.textContent="待验证：服务商已更换，Key 沿用上一个服务商，请点「测试连接」确认";
  const actions=document.createElement("div"); actions.className="provider-card-actions";
  const test=document.createElement("button");
  test.type="button"; test.className="secondary-button"; test.id=`provider-test-${kind}`;
  test.dataset.providerTest=kind; test.textContent="测试连接";
  const badge=document.createElement("span");
  badge.className="provider-badge"; badge.id=`provider-test-badge-${kind}`;
  badge.setAttribute("role","status"); badge.setAttribute("aria-live","polite");
  const save=document.createElement("button");
  save.type="button"; save.className="text-button"; save.dataset.providerSave=kind;
  save.textContent="保存这类";
  actions.append(test,badge,save);
  card.append(head,body,verify,actions);
  return card;
}
function providerLabel(forId,text,control,fieldId,extraClass){
  const label=document.createElement("label");
  label.className=`provider-field${extraClass?` ${extraClass}`:""}`;
  label.htmlFor=forId;
  if(fieldId)label.id=fieldId;
  const span=document.createElement("span"); span.textContent=text;
  label.append(span,control);
  return label;
}
function providerSelect(id,dataKey,kind){
  const select=document.createElement("select");
  select.id=id; select.dataset[dataKey]=kind;
  return select;
}
function providerInput(id,dataKey,kind,options={}){
  const input=document.createElement("input");
  input.id=id; input.type="text"; input.autocomplete="off";
  if(options.placeholder)input.placeholder=options.placeholder;
  if(dataKey)input.dataset[dataKey]=kind;
  return input;
}
function providerInsecureRow(kind){
  const label=document.createElement("label");
  label.className="provider-insecure hidden"; label.id=`provider-insecure-field-${kind}`;
  const box=document.createElement("input");
  box.type="checkbox"; box.id=`provider-insecure-${kind}`; box.dataset.providerInsecure=kind;
  const span=document.createElement("span");
  span.textContent="允许明文 http:// 地址（非本机内网地址需要显式勾选并自担风险）";
  label.append(box,span);
  return label;
}
function providerKeyRow(kind){
  const saved=providerSaved(kind);
  const managed=saved.key_source==="managed";
  const label=document.createElement("label");
  label.className="provider-field provider-key-field"; label.htmlFor=`provider-key-${kind}`;
  const span=document.createElement("span"); span.textContent="API Key";
  const input=document.createElement("input");
  input.id=`provider-key-${kind}`; input.type="password"; input.autocomplete="off";
  input.placeholder=managed?"由平台提供（环境变量托管）":(saved.key_set?`已保存 ${saved.key_hint||""}，留空不修改`:"粘贴 API Key（只保存在本机）");
  input.readOnly=managed;
  if(managed)input.setAttribute("aria-describedby",`provider-key-hint-${kind}`);
  const hint=document.createElement("p");
  hint.className="form-hint"; hint.id=`provider-key-hint-${kind}`;
  hint.textContent=managed
    ?"由平台提供：Key 来自部署方的环境变量，这里只读。"
    :(saved.key_set?`已保存 ${saved.key_hint||""}；留空表示不修改，填写新 Key 会覆盖。`:"未配置 Key：填好后先点「测试连接」确认可用，再保存。");
  label.append(span,input,hint);
  return label;
}
function renderProviderPanel(){
  const ready=providerCatalogReady();
  const note=$("#provider-catalog-note"), cards=$("#provider-cards"), legacy=$("#provider-legacy");
  if(note){
    note.classList.toggle("hidden",ready);
    if(!ready)note.textContent="后端未就绪：GET /api/workspace 还没有返回服务商目录（catalog），现在只能按旧版单 Key 方式配置。等后端升级后重新打开这个面板，就会出现三类模型卡片。";
  }
  cards?.classList.toggle("hidden",!ready);
  legacy?.classList.toggle("hidden",ready);
  const save=$("#save-providers");
  if(save)save.textContent=ready?"保存全部":"保存 Key";
  providerDrafts=null;
  if(!ready){renderLegacyProviderState();return;}
  if(!cards)return;
  cards.replaceChildren(...PROVIDER_KINDS.map(buildProviderCard));
  PROVIDER_KINDS.forEach(spec=>fillProviderCard(spec.kind));
  const state=$("#provider-save-state");
  if(state){state.textContent="";state.setAttribute("role","status");}
}
function renderLegacyProviderState(){
  const key=$("#provider-api-key"); if(key)key.value="";
  const hint=$("#provider-key-hint");
  if(hint)hint.textContent=workspaceConfig?.needs_key_fix
    ?"当前 Key 含中文或空格，必须重新粘贴有效 Key"
    :workspaceConfig?.api_key_set
      ?`已配置 ${workspaceConfig.api_key_hint||""}，留空不修改`
      :"未配置。填写后同时启用 VLM、生图和 LLM。";
  const state=$("#provider-save-state"); if(state)state.textContent="";
}
function fillProviderCard(kind){
  const draft=providerDraft(kind), presets=providerPresets(kind);
  // 已保存的 preset 可能不在「该类支持的预设」里（例如只支持 LLM 的 deepseek 被存到了 vlm），回落到第一个可用预设。
  if(!presets.some(item=>item.id===draft.preset))draft.preset=presets[0]?.id||PROVIDER_CUSTOM_PRESET;
  const presetSelect=providerField(kind,"preset");
  if(presetSelect){
    presetSelect.replaceChildren(...presets.map(item=>{
      const option=document.createElement("option");
      option.value=item.id; option.textContent=item.label||item.id;
      return option;
    }));
    presetSelect.value=draft.preset;
    presetSelect.disabled=presets.length===0;
  }
  paintProviderStatus(kind);
  paintProviderVerifyHint(kind);
  fillProviderModels(kind);
  toggleProviderBaseField(kind);
  paintProviderSavedTest(kind);
}
function toggleProviderBaseField(kind){
  const draft=providerDraft(kind);
  const custom=draft.preset===PROVIDER_CUSTOM_PRESET;
  providerField(kind,"base-field")?.classList.toggle("hidden",!custom);
  const baseInput=providerField(kind,"base-url");
  if(baseInput&&custom&&!baseInput.value)baseInput.value=draft.baseUrl||"";
  const insecure=providerField(kind,"insecure-field");
  const insecureBox=providerField(kind,"insecure");
  const plainHttp=custom&&String(baseInput?.value||draft.baseUrl||"").trim().toLowerCase().startsWith("http://");
  insecure?.classList.toggle("hidden",!plainHttp);
  if(!plainHttp&&insecureBox)insecureBox.checked=false;
}
function fillProviderModels(kind){
  const draft=providerDraft(kind);
  const select=providerField(kind,"model");
  const entry=providerPresetEntry(kind,draft.preset);
  const models=(entry||{}).models||[];
  if(select){
    const options=models.map(model=>{
      const option=document.createElement("option");
      option.value=model; option.textContent=model;
      return option;
    });
    const other=document.createElement("option");
    other.value=PROVIDER_CUSTOM_MODEL; other.textContent="其它（手动输入）";
    select.replaceChildren(...options,other);
    select.value=(draft.model&&models.includes(draft.model))?draft.model:PROVIDER_CUSTOM_MODEL;
    draft.model=select.value;
    select.disabled=!entry;
  }
  toggleProviderModelCustom(kind);
}
function toggleProviderModelCustom(kind){
  const draft=providerDraft(kind);
  const useCustom=draft.preset===PROVIDER_CUSTOM_PRESET||draft.model===PROVIDER_CUSTOM_MODEL;
  providerField(kind,"model-custom-field")?.classList.toggle("hidden",!useCustom);
  const input=providerField(kind,"model-custom");
  if(input&&useCustom&&!input.value)input.value=draft.customModel||"";
}
function providerModelValue(kind){
  const draft=providerDraft(kind);
  if(draft.preset===PROVIDER_CUSTOM_PRESET||draft.model===PROVIDER_CUSTOM_MODEL){
    return (providerField(kind,"model-custom")?.value||"").trim();
  }
  return draft.model;
}
function collectProviderPayload(kind){
  const draft=providerDraft(kind);
  const payload={preset:draft.preset,model:providerModelValue(kind)};
  const key=(providerField(kind,"key")?.value||"").trim();
  if(key)payload.api_key=key;
  if(draft.preset===PROVIDER_CUSTOM_PRESET){
    payload.base_url=(providerField(kind,"base-url")?.value||"").trim();
    payload.allow_insecure=Boolean(providerField(kind,"insecure")?.checked);
  }
  return payload;
}
function validateProviderDraft(kind){
  const draft=providerDraft(kind), spec=providerKindSpec(kind);
  const payload=collectProviderPayload(kind);
  if(!payload.model)return {payload,message:`${spec.label}：请选择模型，或选「其它（手动输入）」后填模型名`};
  if(draft.preset===PROVIDER_CUSTOM_PRESET&&!payload.base_url)return {payload,message:`${spec.label}：自定义服务商必须填写接口地址`};
  // 换了服务商又没填新 Key：Key 来自上一个服务商、还没在当前服务商上验证过，卡片要降级为「待验证」。
  if(providerPresetChangedWithoutKey(kind,payload))providerMarkPending(kind);
  else if(String(payload.api_key||"").trim())providerClearPending(kind);
  return {payload,message:""};
}
async function testProviderConnection(kind){
  const spec=providerKindSpec(kind), saved=providerSaved(kind), button=providerField(kind,"test");
  const {payload,message}=validateProviderDraft(kind);
  if(message){paintProviderBadge(kind,"error",`✗ ${message}`);return;}
  const typedKey=payload.api_key||"";
  if(!typedKey&&!saved.key_set&&saved.key_source!=="managed"){
    paintProviderBadge(kind,"error","✗ 请先填写 API Key");
    providerField(kind,"key")?.focus();
    return;
  }
  if(button)button.disabled=true;
  paintProviderBadge(kind,"loading","检测中…");
  try{
    const data=await api(`/api/workspace/providers/${encodeURIComponent(kind)}/test`,{method:"POST",body:JSON.stringify(payload)});
    if(data?.ok){
      // 测试连通说明这个 Key 在当前服务商上可用：撤掉「待验证」提示，卡片恢复「已配置」。
      providerClearPending(kind);
      paintProviderStatus(kind);
      paintProviderVerifyHint(kind);
      const latency=Number(data.latency_ms);
      paintProviderBadge(kind,"ok",`✓ 已连通${Number.isFinite(latency)?` ${Math.round(latency)}ms`:""}`);
    }else{
      paintProviderBadge(kind,"error",`✗ ${providerTestText(data)}`);
    }
  }catch(error){
    paintProviderBadge(kind,"error",`✗ ${providerTestFailureText(error)}`);
  }finally{if(button)button.disabled=false;}
}
function providerSaveFailed(error){
  const state=$("#provider-save-state");
  if(!state)return;
  state.setAttribute("role","alert");
  state.textContent=`保存失败：${error?.detail||error?.message||"未知原因"}`;
}
function providerSavedOk(){
  const state=$("#provider-save-state");
  if(state){state.setAttribute("role","status");state.textContent="已保存";}
  renderProviderState();
  renderConfigHint(null);
  sessionStorage.removeItem("jic_create_onboarding_skipped");
  hideModal("onboarding-modal");
}
async function saveProviderKind(kind){
  if(providerPanelBusy)return;
  const {payload,message}=validateProviderDraft(kind);
  if(message){paintProviderBadge(kind,"error",`✗ ${message}`);return;}
  providerPanelBusy=true;
  const button=providerField(kind,"test");
  try{
    workspaceConfig=await api("/api/workspace",{method:"PUT",body:JSON.stringify({providers:{[kind]:payload}})});
    providerDrafts=null;
    renderProviderPanel();
    paintProviderBadge(kind,"ok","✓ 已保存");
    providerSavedOk();
    const spec=providerKindSpec(kind);
    toast(providerIsPending(kind)
      ?`${spec.label} 配置已保存；服务商已更换，请点「测试连接」确认 Key 可用`
      :`${spec.label} 配置已保存`);
  }catch(error){
    paintProviderBadge(kind,"error",`✗ 保存失败：${error?.detail||error?.message||"未知原因"}`);
    toast(error.message,true);
  }finally{providerPanelBusy=false;if(button)button.disabled=false;}
}
function openProviderModal(){
  loadWorkspaceConfig().then(()=>{
    providerDrafts=null;
    renderProviderPanel();
    showModal("provider-modal");
  });
}
function closeProviderModal(){hideModal("provider-modal");}
async function saveProviders(){
  if(providerPanelBusy)return;
  if(!providerCatalogReady())return saveLegacyProviders();
  const state=$("#provider-save-state"), button=$("#save-providers");
  const providers={};
  for(const spec of PROVIDER_KINDS){
    const {payload,message}=validateProviderDraft(spec.kind);
    if(message){
      paintProviderBadge(spec.kind,"error",`✗ ${message}`);
      if(state){state.setAttribute("role","alert");state.textContent=message;}
      const draft=providerDraft(spec.kind);
      const focusId=!payload.model?"model-custom":(draft.preset===PROVIDER_CUSTOM_PRESET&&!payload.base_url?"base-url":"preset");
      providerField(spec.kind,focusId)?.focus();
      return;
    }
    providers[spec.kind]=payload;
  }
  providerPanelBusy=true;
  if(button)button.disabled=true;
  if(state){state.setAttribute("role","status");state.textContent="保存中…";}
  try{
    workspaceConfig=await api("/api/workspace",{method:"PUT",body:JSON.stringify({providers})});
    // 再取一次真实状态：哪几类"已配好"以服务端 GET 为准，避免提示已保存、卡片却仍显示未配置。
    let refreshFailed=false;
    try{
      workspaceConfig=await UI.request("/api/workspace");
    }catch(error){
      refreshFailed=!isViewCancelled(error);
    }
    providerDrafts=null;
    renderProviderPanel();
    providerSavedOk();
    if(refreshFailed){
      toast("配置已保存，但没能取回最新状态：请关掉面板重新打开确认",true);
    }else{
      const missing=providerMissingKeyCount();
      toast(missing
        ?`配置已保存；仍有 ${missing} 类未填 API Key（未填的模型暂不可用）`
        :"三类模型配置已保存");
    }
  }catch(error){
    providerSaveFailed(error);
    toast(error.message,true);
  }finally{providerPanelBusy=false;if(button)button.disabled=false;}
}
// 后端还没返回 catalog 时退回旧版单 Key 方式（v2 合同：一个 api_key 兜底三类）。
async function saveLegacyProviders(){
  const button=$("#save-providers"),state=$("#provider-save-state");
  const key=$("#provider-api-key")?.value.trim()||"";
  if(!key&&!workspaceConfig?.api_key_set){
    if(state)state.textContent="请填写 API Key";
    return;
  }
  if(key&&!/^[\x21-\x7e]{4,800}$/.test(key)){
    if(state)state.textContent="Key 只能包含英文、数字和符号，不能含中文或空格";
    return;
  }
  if(button)button.disabled=true; if(state)state.textContent="保存中…";
  try{
    const payload=key?{api_key:key}:{};
    workspaceConfig=await api("/api/workspace",{method:"PUT",body:JSON.stringify(payload)});
    const input=$("#provider-api-key");if(input)input.value="";
    renderProviderState();
    if(state)state.textContent="已保存";
    toast("API Key 已保存，VLM、生图和 LLM 已同时启用");
    providerSavedOk();
    setTimeout(closeProviderModal,500);
  }catch(error){if(state)state.textContent="保存失败";toast(error.message,true);}
  finally{if(button)button.disabled=false;}
}
function bindProviderPanel(){
  const cards=$("#provider-cards");
  cards?.addEventListener("change",event=>{
    const target=event.target;
    if(!(target instanceof HTMLElement))return;
    if(target.dataset.providerPreset)return onProviderPresetChange(target.dataset.providerPreset);
    if(target.dataset.providerModel)return onProviderModelChange(target.dataset.providerModel);
    if(target.dataset.providerBase||target.dataset.providerInsecure){
      const kind=target.dataset.providerBase||target.dataset.providerInsecure;
      toggleProviderBaseField(kind);
      return paintProviderBadge(kind,"","");
    }
  });
  cards?.addEventListener("input",event=>{
    const target=event.target;
    if(!(target instanceof HTMLElement))return;
    const kind=target.dataset.providerBase||target.dataset.providerModelCustom;
    if(kind){toggleProviderBaseField(kind);paintProviderBadge(kind,"","");}
  });
  cards?.addEventListener("click",event=>{
    const target=event.target instanceof HTMLElement?event.target.closest("[data-provider-test],[data-provider-save],[data-provider-goto]"):null;
    if(!target)return;
    if(target.dataset.providerGoto){
      const kind=target.dataset.providerGoto;
      $("#provider-card-"+kind)?.scrollIntoView({block:"nearest"});
      providerField(kind,"preset")?.focus();
      return;
    }
    if(target.dataset.providerTest)return testProviderConnection(target.dataset.providerTest);
    if(target.dataset.providerSave)return saveProviderKind(target.dataset.providerSave);
  });
}
function onProviderPresetChange(kind){
  const draft=providerDraft(kind);
  const select=providerField(kind,"preset");
  draft.preset=select?.value||draft.preset;
  const entry=providerPresetEntry(kind,draft.preset);
  const models=(entry||{}).models||[];
  draft.model=(draft.preset===PROVIDER_CUSTOM_PRESET||!models.length)?PROVIDER_CUSTOM_MODEL:models[0];
  if(draft.preset!==PROVIDER_CUSTOM_PRESET)draft.baseUrl=(entry||{}).base_url||draft.baseUrl;
  fillProviderModels(kind);
  toggleProviderBaseField(kind);
  paintProviderBadge(kind,"","");
  // 换服务商后立刻体现「旧 Key 待验证」，不用等保存；切回原服务商会自动撤销。
  if(providerPresetChangedWithoutKey(kind,collectProviderPayload(kind)))providerMarkPending(kind);
  else providerClearPending(kind);
  paintProviderStatus(kind);
  paintProviderVerifyHint(kind);
}
function onProviderModelChange(kind){
  const draft=providerDraft(kind);
  const select=providerField(kind,"model");
  if(select)draft.model=select.value;
  if(draft.model===PROVIDER_CUSTOM_MODEL){
    const input=providerField(kind,"model-custom");
    toggleProviderModelCustom(kind);
    input?.focus();
  }else{
    toggleProviderModelCustom(kind);
  }
  paintProviderBadge(kind,"","");
}
// 未配置 Key 时的常驻可操作提示：onboarding 被「稍后配置」关掉后，主界面仍有入口。
function renderConfigHint(config){
  const hint=$("#config-hint"); if(!hint)return;
  const needed=Boolean(config&&config.onboarding_required);
  hint.classList.toggle("hidden",!needed);
  if(!needed)return;
  const textEl=$("#config-hint-text");
  if(textEl)textEl.textContent="生图、读图与文案生成暂不可用；采集、选题、任务与复盘可以照常浏览，配置后立刻可用。";
}
function initWorkspace(){
  loadWorkspaceConfig().then(config=>{
    const skipped=sessionStorage.getItem("jic_create_onboarding_skipped")==="1";
    if(config?.onboarding_required&&!skipOnboarding()&&!skipped)showModal("onboarding-modal");
    if(config)renderConfigHint(config);
    if(config)loadCreatorStatus(false);
  });
  $("#onboarding-later")?.addEventListener("click",()=>{
    sessionStorage.setItem("jic_create_onboarding_skipped","1");
    hideModal("onboarding-modal");
    toast("已跳过配置：生图与文案生成暂不可用，可随时点顶部横幅补配 Key");
  });
  $("#config-hint-open")?.addEventListener("click",openProviderModal);
  $("#config-hint-close")?.addEventListener("click",()=>$("#config-hint")?.classList.add("hidden"));
  $("#save-style")?.addEventListener("click",saveAccountStyle);
  $$("[data-open-providers]").forEach(btn=>btn.addEventListener("click",openProviderModal));
  $("#provider-close")?.addEventListener("click",closeProviderModal);
  $("#save-providers")?.addEventListener("click",saveProviders);
  bindProviderPanel();
  $("#onboarding-configure")?.addEventListener("click",()=>openProviderModal());
  $("#creator-config-open")?.addEventListener("click",()=>showModal("creator-modal"));
  $("#creator-cookie-later")?.addEventListener("click",()=>hideModal("creator-modal"));
  $("#creator-cookie-save")?.addEventListener("click",saveCreatorCookie);
}

// ---- 创作者数据 -----------------------------------------------------------
async function loadCreatorStatus(autoOpen=false){
  try{
    const status=await viewApi("/api/creator/status");
    const chip=$("#creator-status"),message=$("#creator-message"),dataEl=$("#creator-data");
    if(chip){chip.textContent=status.configured?"已配置":"未配置";chip.className=`status-chip${status.configured?" ready":" warning"}`;}
    if(message)message.textContent=status.message;
    if(!status.configured){
      if(dataEl)dataEl.innerHTML='<div class="empty-panel"><span>CREATOR DATA</span><h3>暂无真实样本</h3><p>配置创作者平台 Cookie 后才会读取；本机日报数字不会冒充创作者数据。</p></div>';
      if(autoOpen&&!skipOnboarding())showModal("creator-modal");
      return;
    }
    if(dataEl)dataEl.innerHTML='<div class="result-card muted">正在读取创作者平台真实数据…</div>';
    const overview=await viewApi("/api/creator/overview");
    if(overview.status==="error"||!overview.metrics){
      if(message)message.textContent=overview.message||"创作者数据读取失败";
      if(dataEl)dataEl.innerHTML=`<div class="result-card error">${escapeHtml(overview.message||"创作者数据读取失败")}<br><span class="form-hint">不会用本机推测值替代。</span></div>`;
      return;
    }
    const m=overview.metrics;
    const num=value=>value==null?"—":Number(value).toLocaleString();
    const rate=value=>value==null?"—":`${(Number(value)*100).toFixed(1)}%`;
    if(message)message.textContent=overview.message||"已从创作者平台读取真实数据";
    if(dataEl)dataEl.innerHTML=`
      <div class="metric-grid creator-metric-grid">
        <article><header><span>曝光</span><b>VIEWS</b></header><strong>${num(m.total_views)}</strong><small>中位 ${num(m.median_views)}</small></article>
        <article><header><span>点赞</span><b>LIKES</b></header><strong>${num(m.total_likes)}</strong><small>中位 ${num(m.median_likes)}</small></article>
        <article><header><span>收藏</span><b>SAVES</b></header><strong>${num(m.total_collects)}</strong><small>中位 ${num(m.median_collects)}</small></article>
        <article><header><span>互动率</span><b>ENGAGE</b></header><strong>${rate(m.engagement_rate)}</strong><small>赞藏评转 / 曝光</small></article>
      </div>
      <p class="form-hint">${escapeHtml(m.note||"")} 共 ${num(m.notes_count)} 篇作品。</p>`;
  }catch(error){
    if(isViewCancelled(error))return;
    // 接口本身失败也要落到四态：写清失败接口、后端原因与重试，绝不留下永久「正在读取…」。
    const message=$("#creator-message");
    if(message)message.textContent="创作者数据读取失败";
    UI.state($("#creator-data"),{state:"error",path:error.path||"/api/creator/overview",step:"创作者数据",error,retry:()=>loadCreatorStatus(false)});
    toast(error.message,true);
  }
}
async function saveCreatorCookie(){
  const cookie=$("#creator-cookie-input")?.value.trim()||"";
  if(!cookie)return toast("请先粘贴创作者 Cookie",true);
  const button=$("#creator-cookie-save"); if(button)button.disabled=true;
  try{
    await api("/api/creator/cookie",{method:"PUT",body:JSON.stringify({cookie})});
    $("#creator-cookie-input").value="";hideModal("creator-modal");toast("创作者 Cookie 已保存");
    loadCreatorStatus(false);
  }catch(error){toast(error.message,true);}
  finally{if(button)button.disabled=false;}
}


// ---- 选题工作台自动排序 ---------------------------------------------------
async function loadPlanner(){
  const picks=$("#planner-picks"),count=$("#planner-count");
  if(!picks)return;
  try{
    const [trends,topics]=await Promise.all([viewApi("/api/trends?limit=5"),viewApi("/api/topics")]);
    const trendItems=(trends||[]).slice().sort((a,b)=>(b.final_priority||0)-(a.final_priority||0)).slice(0,2);
    const target=$("#topic-target")?.value||"save_rate";
    const topicItems=(topics||[]).slice().sort((a,b)=>(b.prediction?.predictions?.[target]?.potential_score||0)-(a.prediction?.predictions?.[target]?.potential_score||0)).slice(0,3);
    const parts=[];
    trendItems.forEach(item=>{
      parts.push(`<article class="planner-pick"><div class="meta"><span class="tag">热点证据</span><span>${escapeHtml(item.tier||"未分层")}</span><span>优先级 ${Number(item.final_priority||0).toFixed(1)}</span></div><h3>${escapeHtml(item.title||item.content_id)}</h3><p>${escapeHtml((item.reason||item.explanation||"按现有分数排序，未补造数据").slice(0,100))}</p><div class="planner-pick-actions"><button class="text-button" data-planner-detail="${escapeAttr(item.content_id)}">查看证据与模板</button></div></article>`);
    });
    topicItems.forEach(item=>{
      parts.push(`<article class="planner-pick"><div class="meta"><span class="tag">选题卡</span><span>${escapeHtml(item.content_function||"内容")}</span></div><h3>${escapeHtml(item.title)}</h3><p>${escapeHtml(item.angle||item.user_problem||"")}</p><div class="planner-pick-actions"><button class="text-button" data-planner-job="${item.id}">直接成稿</button></div></article>`);
    });
    picks.innerHTML=parts.join("")||'<div class="empty-panel"><span>NO REAL SAMPLE</span><h3>暂无真实样本</h3><p>先到信号采集拿到证据，或在上方生成选题卡；系统不会用假数据凑满 3 条。想让选题更贴身，先把经营简报填完。</p><button type="button" class="primary-button" data-go-profile>去填经营简报（6 问）</button></div>';
    if(count)count.textContent=parts.length?`${parts.length} 条`:"暂无";
  }catch(error){
    if(isViewCancelled(error))return;
    picks.innerHTML=`<div class="result-card error">${escapeHtml(error.message)}</div>`;
  }
}
$("#planner-picks")?.addEventListener("click",async event=>{
  const detail=event.target.closest("[data-planner-detail]");
  if(detail){
    const card=document.querySelector(`[data-content-id="${CSS.escape(detail.dataset.plannerDetail)}"]`);
    card?.scrollIntoView({behavior:"smooth",block:"center"});
    card?.querySelector('[data-action="trend-detail"]')?.click();
    return;
  }
  const jobButton=event.target.closest("[data-planner-job]");
  if(jobButton){
    jobButton.disabled=true;
    try{
      if(!(await confirmDiscardJobDraft(null))){return;}
      currentJob=await api("/api/jobs",{method:"POST",body:JSON.stringify({topic_card_id:Number(jobButton.dataset.plannerJob),background:true})});
      toast("内容任务已创建，正在打开内容工厂");showView("factory");renderJob(currentJob,{force:true});pollJobDraft(currentJob.id);
    }catch(error){toast(error.message,true);}
    finally{jobButton.disabled=false;}
  }
});

// ---- 内容工厂：配图 / 预览 / VLM ------------------------------------------
let selectedCoverUrl="";
let selectedAssetName="";
function extractTags(text){
  const tags=[]; const regex=/#([^#\s]{1,20})/g; let match;
  while((match=regex.exec(text||""))){if(!tags.includes(match[1]))tags.push(match[1]);}
  return tags.slice(0,8);
}
function renderPreview(){
  if(!currentJob)return;
  const title=$("#job-title")?.value.trim()||"标题会在这里出现";
  const body=$("#job-body")?.value.trim()||"正文预览会随着编辑实时更新。";
  const tags=extractTags(body);
  const plain=body.replace(/#[^#\s]{1,20}/g,"").trim();
  if($("#preview-title"))$("#preview-title").textContent=title;
  if($("#preview-text"))$("#preview-text").textContent=plain.slice(0,140)||"正文预览会随着编辑实时更新。";
  if($("#preview-tags"))$("#preview-tags").innerHTML=tags.map(tag=>`<span>#${escapeHtml(tag)}</span>`).join("");
  const cover=$("#preview-cover"),empty=$("#preview-cover-empty");
  if(cover&&empty){
    if(selectedCoverUrl){cover.src=selectedCoverUrl;cover.hidden=false;empty.hidden=true;}
    else{cover.hidden=true;empty.hidden=false;}
  }
}
function publishDraftValues(){
  const title=$("#publish-edit-title")?.value.trim();
  const body=$("#publish-edit-body")?.value.trim();
  const tags=splitPublishTags($("#publish-edit-tags")?.value||"");
  return {
    title: title ?? currentJob?.selected_title ?? "",
    body: body ?? currentJob?.body ?? "",
    tags: tags.length?tags:(currentJob?.tags||[]),
  };
}
function renderPublishPreview(){
  if(!currentJob)return;
  const draft=publishDraftValues();
  const form=currentPublishForm();
  const title=draft.title||(form==="image_only"?"纯图笔记":"还没有可发布的内容");
  const body=draft.body||"";
  const tags=draft.tags.length?draft.tags:extractTags(body);
  if($("#publish-preview-title"))$("#publish-preview-title").textContent=title;
  if($("#publish-preview-text"))$("#publish-preview-text").textContent=body.replace(/#[^#\s]{1,20}/g,"").trim().slice(0,180)||(form==="image_only"?"图片会直接发布，标题和正文留空。":"");
  if($("#publish-preview-tags"))$("#publish-preview-tags").innerHTML=tags.map(tag=>`<span>#${escapeHtml(tag)}</span>`).join("");
  const author=currentPublishSession?.creator_name||publishWorkbench?.account?.display_name||"当前账号";
  const avatar=currentPublishSession?.creator_avatar||"";
  if($("#publish-preview-author"))$("#publish-preview-author").textContent=author;
  if($("#publish-preview-avatar")){
    if(avatar){$("#publish-preview-avatar").src=avatar;$("#publish-preview-avatar").hidden=false;}
    else $("#publish-preview-avatar").hidden=true;
  }
  const cover=$("#publish-preview-cover"),empty=$("#publish-preview-cover-empty");
  if(cover&&empty){
    if(selectedCoverUrl){cover.src=selectedCoverUrl;cover.hidden=false;empty.hidden=true;}
    else{cover.hidden=true;empty.hidden=false;}
  }
  if($("#publish-preview-state"))$("#publish-preview-state").textContent="本机预览";
}
let currentAssets = [];
let currentAssetSummary = {};
let currentImageSetPlan = null;
let assetSaving = false;
function setAssetBusy(busy){
  assetSaving = busy;
  const manager = $("#asset-manager");
  if(manager){ manager.classList.toggle("is-saving", busy); manager.setAttribute("aria-busy", busy ? "true" : "false"); }
}
function selectedAssetIds(){
  return currentAssets.filter(item => item.selected).map(item => Number(item.id));
}
function syncAssetCover(){
  const cover = currentAssets.find(item => item.is_cover);
  selectedCoverUrl = cover ? cover.url : "";
  selectedAssetName = cover ? cover.name : "";
}
function applyAssetsPayload(data){
  if (data && Array.isArray(data.items)) currentAssets = data.items;
  if (data && data.summary) currentAssetSummary = data.summary;
  renderAssetManager(); syncAssetCover(); renderPreview(); renderPublishPreview();
}
async function loadFactoryImages(){
  if(!currentJob) return;
  try{
    const data = await viewApi(`/api/jobs/${currentJob.id}/asset-summary`);
    currentAssets = Array.isArray(data.items) ? data.items : [];
    currentAssetSummary = data.summary || {};
    renderAssetManager(); syncAssetCover(); renderPreview(); renderPublishPreview();
  }catch(error){
    if(isViewCancelled(error))return;
    UI.state($("#factory-images"),{state:"error",path:error.path||`/api/jobs/${currentJob?.id}/asset-summary`,step:"素材清单",error,retry:loadFactoryImages});
    toast(error.message,true);
  }
}
function renderAssetManager(){
  const grid = $("#factory-images"); if(!grid) return;
  const summary = currentAssetSummary || {};
  const selectedCount = Number(summary.selected_count || 0);
  const totalCount = Number(summary.total_count || currentAssets.length || 0);
  if($("#asset-summary")) $("#asset-summary").textContent = totalCount ? `共 ${totalCount} 张 · 已选 ${selectedCount} 张 · 封面按第一张` : "还没有素材";
  const warnings = Array.isArray(summary.warnings) ? summary.warnings : [];
  const warningEl = $("#asset-warnings");
  if(warningEl){ warningEl.hidden = !warnings.length; warningEl.innerHTML = warnings.map(item => `· ${escapeHtml(item)}`).join("<br>"); }
  if(!currentAssets.length){
    grid.innerHTML = '<div class="result-card muted">还没有生成配图。配置生图 API 后点「生成一组配图」，或在上方上传图片。</div>';
    return;
  }
  grid.innerHTML = currentAssets.map((item, index) => {
    const id = Number(item.id);
    const selected = !!item.selected;
    const cover = !!item.is_cover;
    return `<article class="asset-card${cover ? " is-cover" : ""}${selected ? " is-selected" : " is-unselected"}" data-asset-id="${id}">
      <img src="${escapeAttr(item.url)}" alt="${escapeAttr(item.name)}" loading="lazy">
      <div class="asset-card-head"><b>${index + 1}</b><span>${escapeHtml(item.role || item.set_label || "素材")}</span></div>
      <div class="asset-card-meta">
        <span class="asset-score${Number(item.quality_score || 0) >= 75 ? " is-good" : Number(item.quality_score || 0) > 0 ? " is-warn" : ""}">${Number(item.quality_score || 0) ? `质量 ${Number(item.quality_score)}` : "未评估"}</span>
        ${Number(item.manual_score || 0) ? `<span>人工 ${Number(item.manual_score)}/10</span>` : ""}
        ${item.model ? `<span>${escapeHtml(publishShortModel(item.model))}</span>` : ""}
        ${Number(item.generation_ms || 0) ? `<span>${(Number(item.generation_ms) / 1000).toFixed(1)}s</span>` : ""}
      </div>
      <label class="asset-select"><input type="checkbox" data-asset-select="${id}" ${selected ? "checked" : ""}> 选入发布包</label>
      <div class="asset-card-actions">
        <button type="button" class="text-button" data-asset-evaluate="${id}">评估</button>
        <button type="button" class="text-button" data-asset-regenerate="${id}" data-role="${escapeAttr(item.role || "")}">重生成</button>
        <button type="button" class="text-button" data-asset-cover="${id}" ${cover ? "disabled" : ""}>${cover ? "封面" : "设封面"}</button>
        <button type="button" class="text-button" data-asset-up="${id}" ${index === 0 ? "disabled" : ""}>↑</button>
        <button type="button" class="text-button" data-asset-down="${id}" ${index === currentAssets.length - 1 ? "disabled" : ""}>↓</button>
        <button type="button" class="text-button danger-text" data-asset-delete="${id}">删除</button>
      </div>
    </article>`;
  }).join("");
}
async function saveAssetSelection(ids, coverId){
  if(assetSaving) return;
  setAssetBusy(true);
  try{
    const data = await api(`/api/jobs/${currentJob.id}/assets/selection`, {method:"PATCH", body:JSON.stringify({asset_ids:ids, cover_asset_id:coverId ?? null})});
    applyAssetsPayload(data);
  }catch(error){
    // 勾选态没存进服务器时重拉真实状态，避免界面勾选与后端不一致（发布包会用错图）。
    toast(error.message,true);
    await loadFactoryImages();
  } finally { setAssetBusy(false); }
}
async function saveAssetSelectionFromDom(){
  if(assetSaving) return;
  const ids = [...$$("#factory-images [data-asset-select]:checked")].map(el => Number(el.dataset.assetSelect));
  if(!ids.length){ toast("至少保留 1 张图片在发布包里", true); renderAssetManager(); return; }
  const currentCover = currentAssets.find(item => item.is_cover);
  const coverId = currentCover && ids.includes(Number(currentCover.id)) ? Number(currentCover.id) : ids[0];
  try{ await saveAssetSelection(ids, coverId); }catch(error){ toast(error.message, true); await loadFactoryImages(); }
}
async function saveAssetOrder(ids){
  if(assetSaving) return;
  setAssetBusy(true);
  try{
    const data = await api(`/api/jobs/${currentJob.id}/assets/order`, {method:"PATCH", body:JSON.stringify({asset_ids:ids})});
    applyAssetsPayload(data);
  }catch(error){toast(error.message,true); await loadFactoryImages();}
  finally{ setAssetBusy(false); }
}
$("#factory-images")?.addEventListener("change", event => {
  if(!event.target.closest("[data-asset-select]")) return;
  saveAssetSelectionFromDom();
});
$("#factory-images")?.addEventListener("click", async event => {
  if(assetSaving) return;
  const evaluate = event.target.closest("[data-asset-evaluate]");
  if(evaluate){
    const id = Number(evaluate.dataset.assetEvaluate);
    evaluate.disabled = true;
    evaluate.textContent = "评估中…";
    try{
      const data = await api(`/api/jobs/${currentJob.id}/assets/${id}/evaluate`, {method:"POST"});
      const score = Number(data?.quality?.score || 0);
      toast(`质量评分 ${score}${score < 60 ? "，建议重生成" : ""}`);
      await loadFactoryImages();
    }catch(error){toast(error.message,true);}
    finally{evaluate.disabled = false; evaluate.textContent = "评估";}
    return;
  }
  const regenerate = event.target.closest("[data-asset-regenerate]");
  if(regenerate){
    const id = Number(regenerate.dataset.assetRegenerate);
    const role = regenerate.dataset.role || "";
    if(!confirm("重生成这一张？会替换当前图并保留它在整组里的位置。")) return;
    regenerate.disabled = true;
    regenerate.textContent = "重生成中…";
    try{
      const data = await api(`/api/jobs/${currentJob.id}/images/regenerate`, {method:"POST", body:JSON.stringify({
        role,
        count:Number(currentImageSetPlan?.count || currentAssets.length || 3),
        replace_asset_id:id,
      })});
      const model = data?.item?.model;
      toast(`已替换这一张${model ? ` · ${publishShortModel(model)}` : ""}`);
      await loadFactoryImages();
    }catch(error){toast(error.message,true);}
    finally{regenerate.disabled = false; regenerate.textContent = "重生成";}
    return;
  }
  const cover = event.target.closest("[data-asset-cover]");
  if(cover){
    const id = Number(cover.dataset.assetCover);
    const ids = selectedAssetIds(); if(!ids.includes(id)) ids.push(id);
    try{ await saveAssetSelection(ids, id); }catch(error){ toast(error.message, true); }
    return;
  }
  const up = event.target.closest("[data-asset-up]");
  const down = event.target.closest("[data-asset-down]");
  if(up || down){
    const id = Number((up || down).dataset[up ? "assetUp" : "assetDown"]);
    const ids = selectedAssetIds(); const index = ids.indexOf(id);
    if(index < 0) return;
    const swap = up ? index - 1 : index + 1;
    if(swap < 0 || swap >= ids.length) return;
    [ids[index], ids[swap]] = [ids[swap], ids[index]];
    await saveAssetOrder(ids);
    return;
  }
  const del = event.target.closest("[data-asset-delete]");
  if(del){
    if(!confirm("删除这张图片？文件会从任务目录移除。")) return;
    setAssetBusy(true);
    try{
      const data = await api(`/api/jobs/${currentJob.id}/assets/${Number(del.dataset.assetDelete)}`, {method:"DELETE"});
      applyAssetsPayload(data);
      toast("已删除图片");
    }catch(error){toast(error.message,true); await loadFactoryImages();}
    finally{ setAssetBusy(false); }
  }
});
$("#asset-cleanup")?.addEventListener("click", async () => {
  if(!currentJob) return;
  if(!confirm("清理所有未选中的图片文件？此操作不可撤销。")) return;
  try{
    const data = await api(`/api/jobs/${currentJob.id}/assets/cleanup`, {method:"POST"});
    toast(`已清理 ${Number(data.count || 0)} 张未选图片`);
    await loadFactoryImages();
  }catch(error){toast(error.message,true);}
});
function renderImageSetPlan(plan, items, errors){
  currentImageSetPlan=plan||null;
  const box=$("#image-set-plan"); if(!box)return;
  const images=Array.isArray(plan?.images)?plan.images:[];
  if(!images.length){box.hidden=true;box.innerHTML="";return;}
  const generated=new Set((Array.isArray(items)?items:[]).map(item=>Number(item.index)).filter(Boolean));
  const failed=new Set((Array.isArray(errors)?errors:[]).map(item=>Number(item.index)).filter(Boolean));
  box.hidden=false;
  box.innerHTML=`<div class="image-set-plan-head"><b>这一组的分镜</b><span>${images.length} 张 · 同一套人物/光线/配色</span></div>`+
    images.map(item=>{
      const index=Number(item.index);
      const state=generated.has(index)?"已生成":failed.has(index)?"失败":"待生成";
      return `<div class="image-set-plan-item${failed.has(index)?" is-failed":generated.has(index)?" is-done":""}"><i>${escapeHtml(String(item.index||""))}</i><div><b>${escapeHtml(item.role_label||item.role||"配图")}</b><p>${escapeHtml(item.subject||"")}</p><span>${escapeHtml(item.text||"")} · ${state}</span></div></div>`;
    }).join("")+
    (Array.isArray(errors)&&errors.length?`<p class="image-set-plan-error">${errors.map(item=>`第 ${escapeHtml(String(item.index||""))} 张：${escapeHtml(item.error||"生成失败")}`).join("；")}</p>`:"");
}

async function generateImages(){
  if(!currentJob)return toast("请先创建内容任务",true);
  const button=$("#generate-images"); if(button)button.disabled=true;
  const old=button?.textContent; if(button)button.textContent="生成中…";
  try{
    const data=await api(`/api/jobs/${currentJob.id}/images/generate`,{method:"POST",body:JSON.stringify({
      count:Number($("#image-count")?.value||3),style:$("#image-style")?.value||"",mode:"image_set",
    })});
    if(data.plan)renderImageSetPlan(data.plan,data.items,data.errors);
    selectedCoverUrl=data.items?.[0]?.url||"";selectedAssetName=data.items?.[0]?.name||"";
    await loadFactoryImages();
    const usedModel=data.items?.[0]?.model;
    const errors=Array.isArray(data.errors)?data.errors:[];
    toast(`已生成 ${data.count} 张分镜${usedModel?` · ${publishShortModel(usedModel)}`:""}${errors.length?`；${errors.length} 张失败`:""}`);
  }catch(error){toast(error.message,true);}
  finally{if(button){button.disabled=!providerConfigured("image");button.textContent=old;}}
}
$("#generate-images")?.addEventListener("click",generateImages);
function directionCell(label,value){
  return `<div class="visual-direction-cell"><span>${escapeHtml(label)}</span><b>${escapeHtml(value||"待补充")}</b></div>`;
}
function directionList(label,items,tone){
  const list=(Array.isArray(items)?items:[]).filter(Boolean);
  if(!list.length)return "";
  return `<div class="visual-direction-list ${tone||""}"><b>${escapeHtml(label)}</b><ul>${list.slice(0,6).map(item=>`<li>${escapeHtml(item)}</li>`).join("")}</ul></div>`;
}
function renderVisualDirection(data){
  const brief=data?.brief||{};
  const result=$("#vision-result"); if(!result)return;
  result.hidden=false;
  const mode=data?.mode==="llm"?"豆包配图导演":"规则兜底";
  result.innerHTML=`<div class="visual-direction-head"><strong>配图简报</strong><span>${escapeHtml(mode)}${data?.cached?" · 已缓存":""}</span></div>
    <p class="visual-direction-read">${escapeHtml(brief.read||"本批还没有可用的封面总结，按文案本身来画。")}</p>
    <div class="visual-direction-grid">
      ${directionCell("画面主体",brief.subject)}
      ${directionCell("场景",brief.scene)}
      ${directionCell("构图",brief.composition)}
      ${directionCell("配色与光线",brief.colors)}
    </div>
    ${brief.angle?`<p class="visual-direction-angle"><b>这样配的原因：</b>${escapeHtml(brief.angle)}</p>`:""}
    <div class="visual-direction-lists">
      ${directionList("必须出现",brief.must_include,"is-must")}
      ${directionList("避免",brief.avoid,"is-avoid")}
    </div>
    ${brief.image_prompt?`<details class="visual-direction-prompt"><summary>查看完整生图提示词</summary><p>${escapeHtml(brief.image_prompt)}</p></details>`:""}
    ${data?.error?`<p class="form-hint">豆包这次没有返回可用简报，已用规则兜底：${escapeHtml(String(data.error).slice(0,120))}</p>`:""}
    <div class="visual-direction-actions"><button type="button" class="primary-button" id="generate-from-direction">按这个方向生成配图</button><button type="button" class="secondary-button" id="refresh-visual-direction">重新分析</button><span>生成时会自动复用这份简报</span></div>`;
  result.querySelector("#generate-from-direction")?.addEventListener("click",generateImages);
  result.querySelector("#refresh-visual-direction")?.addEventListener("click",()=>requestVisualDirection(true));
}
async function requestVisualDirection(refresh=false){
  if(!currentJob)return toast("请先创建或选择一篇内容",true);
  const button=$("#analyze-image");const old=button?.textContent;
  if(button){button.disabled=true;button.textContent=refresh?"重新分析…":"读取本批图片…";}
  const result=$("#vision-result"); if(result){result.hidden=false;result.textContent=refresh?"正在重新读取本批图片并生成配图方向…":"正在对照本批图片和当前文案生成配图方向…";}
  try{
    const data=await api(`/api/jobs/${currentJob.id}/visual-direction`,{method:"POST",body:JSON.stringify({refresh:Boolean(refresh)})});
    renderVisualDirection(data);
  }catch(error){
    if(result)result.innerHTML=`<strong>配图方向生成失败</strong><p>${escapeHtml(error.message)}</p>`;
    toast(error.message,true);
  }finally{if(button){button.disabled=false;button.textContent=old;}}
}
$("#analyze-image")?.addEventListener("click",async()=>{
  const source=$("#vision-image-url")?.value.trim()||"";
  if(!source){await requestVisualDirection();return;}
  const button=$("#analyze-image"); if(button)button.disabled=true;
  const result=$("#vision-result"); if(result){result.hidden=false;result.textContent="分析中…";}
  try{
    const data=await api("/api/vision/analyze",{method:"POST",body:JSON.stringify({image_url:source,job_id:currentJob?.id})});
    if(result)result.innerHTML=`<strong>VLM 分析</strong><p>${escapeHtml(data.analysis).replace(/\n/g,"<br>")}</p>`;
  }catch(error){if(result)result.textContent=error.message;}
  finally{if(button)button.disabled=false;}
});
["#job-title","#job-hook","#job-body"].forEach(selector=>$(selector)?.addEventListener("input",renderPreview));
$("#publish-preview-refresh")?.addEventListener("click",async()=>{if(!currentJob)return;await loadPublishCenter();toast("已从最新保存内容刷新");});

// ---- 命令面板 -------------------------------------------------------------
function initPalette(){
  if(!window.UI||!UI.palette)return;
  const views=[
    ["signals","信号采集","采集","关键词、用户搜索与手动证据","radar"],
    ["trends","选题工作台","选题","自动排序、账号风格与选题卡","flame"],
    ["factory","内容工厂","生产","文案、配图与小红书预览","pen"],
    ["publish","发布中心","发布","预览、检查与发布","send"],
    ["ops","运营日报","复盘","创作者数据、周报与门禁","chart"],
    ["risk","风险与异常","复盘","稳定性、动作日志与版权","shield"],
    ["accounts","目标账号","资料","观察同赛道账号","users"],
    ["knowledge","知识中心","资料","检索可引用的知识块","book"],
    ["profile","经营简报","设置","账号的长期主题与人群","sliders"],
  ];
  UI.palette.register(views.map(([view,title,group,hint,icon])=>({
    id:`view-${view}`,title,group,hint,icon,run:()=>showView(view),
  })));
  UI.palette.register([
    {id:"action-collect",title:"去采集信号",group:"动作",hint:"打开信号采集",icon:"radar",run:()=>{showView("signals");const input=$("#signal-keyword");if(input)input.focus();}},
    {id:"action-topics",title:"生成选题卡",group:"动作",hint:"打开选题工作台",icon:"layers",run:()=>showView("trends")},
    {id:"action-publish",title:"做发布前检查",group:"动作",hint:"打开发布中心",icon:"send",run:()=>showView("publish")},
    {id:"action-providers",title:"配置模型 API",group:"设置",hint:"生图 / VLM / LLM",icon:"sliders",run:()=>openProviderModal()},
  ]);
  const trigger=$("#command-trigger");
  if(trigger)trigger.addEventListener("click",()=>UI.palette.open());
}

// ---- 发布步骤导航 / Cookie 折叠 / 今日待办 ---------------------------------
function initPublishNav(){
  const nav=$("#publish-step-nav"); if(!nav)return;
  const links=[...nav.querySelectorAll("a[href^='#']")];
  links.forEach(link=>link.addEventListener("click",event=>{
    const target=$(link.getAttribute("href")); if(!target)return;
    event.preventDefault();
    target.scrollIntoView({behavior:"smooth",block:"start"});
  }));
  if(!("IntersectionObserver" in window))return;
  const observer=new IntersectionObserver(entries=>{
    entries.forEach(entry=>{
      if(!entry.isIntersecting)return;
      links.forEach(link=>link.classList.toggle("is-current",link.getAttribute("href")==="#"+entry.target.id));
    });
  },{rootMargin:"-30% 0px -55% 0px"});
  links.forEach(link=>{const target=$(link.getAttribute("href"));if(target)observer.observe(target);});
}
function initCookiePanel(){
  const panel=$("#cookie-panel"),toggle=$("#cookie-panel-toggle");
  if(!panel||!toggle)return;
  toggle.addEventListener("click",()=>{
    const collapsed=panel.classList.toggle("is-collapsed");
    toggle.textContent=collapsed?"管理登录":"收起";
    toggle.setAttribute("aria-expanded",collapsed?"false":"true");
  });
}
function initConfirmModal(){
  const modal=$("#confirm-modal");
  if(!modal)return;
  document.addEventListener("keydown",event=>{
    if(event.key==="Escape"&&!modal.classList.contains("hidden")){event.preventDefault();hideModal("confirm-modal");}
  });
  const openBtn=$("#open-confirm");
  if(openBtn)openBtn.addEventListener("click",()=>{setTimeout(()=>{const box=$("#confirm-check");if(box)box.focus();},0);});
}

let ownerAccountsState = {items:[], current:""};
async function loadOwnerAccounts(){
  const select = $("#owner-account-select"); if(!select) return;
  let data;
  try{
    data = await api("/api/owner-accounts");
  }catch(error){
    // 账号列表读不到时不能留空下拉框：写出失败原因并还原当前账号，避免"一个账号都没有"的错觉。
    const previous = ownerAccountsState.current || "";
    select.innerHTML = `<option value="${escapeAttr(previous)}">账号列表加载失败：${escapeHtml(error.message)}</option>`;
    select.value = previous;
    toast(`账号列表读取失败：${error.message}`, true);
    return;
  }
  ownerAccountsState = {items:data.items || [], current:data.current_account_id || ""};
  select.innerHTML = ownerAccountsState.items.map(item=>`<option value="${escapeAttr(item.id)}">${escapeHtml(item.display_name || item.id)}</option>`).join("");
  select.value = ownerAccountsState.current;
  applyCurrentAccountStyle();
}
async function switchOwnerAccount(accountId){
  if(!accountId) return;
  const select=$("#owner-account-select");
  const previous=ownerAccountsState.current || "";
  try{
    await api(`/api/owner-accounts/${encodeURIComponent(accountId)}/activate`, {method:"POST"});
  }catch(error){
    // 切换没成功就把下拉框退回原账号：否则下拉显示新账号、数据还是旧账号，同屏自相矛盾。
    if(select) select.value = previous;
    toast(`切换账号失败：${error.message}`, true);
    return;
  }
  try{
    await loadOwnerAccounts();
    await loadTopics();
    await loadPlanner();
    await loadJobs();
    if($("#publish-jobs")) await loadPublishCenter();
    toast(`已切换到 ${select?.selectedOptions[0]?.textContent || "当前账号"}`);
  }catch(error){
    toast(`账号已切换，但部分数据刷新失败：${error.message}`, true);
  }
}
async function createOwnerAccount(){
  const input = window.prompt("新账号名称（例如：主账号 / 副账号）");
  const displayName = (input || "").trim(); if(!displayName) return;
  try{
    const created = await api("/api/owner-accounts", {method:"POST", body:JSON.stringify({display_name:displayName})});
    await loadOwnerAccounts();
    await switchOwnerAccount(created.id);
  }catch(error){
    toast(`新建账号「${displayName}」失败：${error.message}`, true);
  }
}
function initOwnerAccounts(){
  const select = $("#owner-account-select");
  if(select) select.addEventListener("change", ()=>switchOwnerAccount(select.value).catch(e=>toast(e.message,true)));
  const button = $("#owner-account-new");
  if(button) button.addEventListener("click", ()=>createOwnerAccount().catch(e=>toast(e.message,true)));
  loadOwnerAccounts().catch(e=>toast(e.message,true));
}
loadHealth().then(()=>{initPalette();initPublishNav();initCookiePanel();initTopicsBatch();initWorkspace();initConfirmModal();initOwnerAccounts();if($("#view-signals")?.classList.contains("is-active"))showView("signals");});
loadProfile();

// ---- Cookie管理 ----
function toggleCookieCard(cardId){
  const card=$("#"+cardId);
  const isHidden=card.classList.contains("hidden");
  // 关闭所有卡片
  $$(".cookie-task-card").forEach(c=>c.classList.add("hidden"));
  // 如果之前是隐藏的则打开
  if(isHidden)card.classList.remove("hidden");
}
$("#btn-cookie-manual").addEventListener("click",()=>toggleCookieCard("card-cookie-manual"));
$("#btn-cookie-login").addEventListener("click",()=>toggleCookieCard("card-cookie-login"));
$$(".cookie-task-close").forEach(btn=>btn.addEventListener("click",()=>toggleCookieCard(btn.dataset.close)));
async function loadCookieStatus(){
  try{
    const data=await viewApi("/api/xhs/cookie");
    const statusEl=$("#xhs-cookie-status");
    if(data.configured){
      const ready=data.has_web_session;
      statusEl.textContent=ready?"Cookie已配置":"Cookie不完整";
      statusEl.className=`status-chip${ready?" ready":" warning"}`;
    }else{
      statusEl.textContent="Cookie未配置";
      statusEl.className="status-chip warning";
    }
    const detailEl=$("#xhs-cookie-detail");
    if(data.configured){
      detailEl.style.display="";
      $("#xhs-cookie-keys").textContent=data.key_cookies.length?data.key_cookies.join("、"):"无关键Cookie";
      const srcLabel=data.cookie_source==="env"?"环境变量":data.cookie_source==="file"?"本地文件":"—";
      $("#xhs-cookie-source").textContent=srcLabel;
      $("#xhs-cookie-preview").textContent=data.masked_preview||"—";
    }else{
      detailEl.style.display="none";
    }
    if(data.login_browser_running)startCookieLoginPolling();
  }catch(e){
    if(isViewCancelled(e))return;
    $("#xhs-cookie-status").textContent="检查失败";
  }
}
$("#xhs-cookie-save").addEventListener("click",async()=>{
  const cookies=$("#xhs-cookie-input").value.trim();
  if(!cookies)return toast("请先粘贴Cookie值",true);
  $("#xhs-cookie-save").disabled=true;
  try{
    const result=await api("/api/xhs/cookie",{method:"PUT",body:JSON.stringify({cookies})});
    toast(result.message);
    $("#xhs-cookie-input").value="";
    loadCookieStatus();loadHealth();
  }catch(e){toast(e.message,true);}
  finally{$("#xhs-cookie-save").disabled=false;}
});
$("#xhs-cookie-login").addEventListener("click",async()=>{
  $("#xhs-cookie-login").disabled=true;
  try{
    const result=await api("/api/xhs/cookie/login",{method:"POST"});
    toast(result.message);
    startCookieLoginPolling();
  }catch(e){toast(e.message,true);$("#xhs-cookie-login").disabled=false;}
});
function cookieLoginStatusLabel(status){
  return({starting:"正在启动浏览器",waiting_login:"等待你完成登录",login_detected:"已检测到登录",saving_cookie:"正在保存Cookie",completed:"Cookie已保存",failed:"登录失败",timeout:"等待登录超时"})[status]||status;
}
function renderCookieLoginStatus(data){
  $("#cookie-login-status").textContent=cookieLoginStatusLabel(data.status);
  const lightEl=$("#cookie-login-light");
  const isTerminal=data.terminal;
  lightEl.className=isTerminal?(data.status==="completed"?"done":"failed"):"running";
  $("#xhs-cookie-login").disabled=!isTerminal;
  if(data.status==="completed"){loadCookieStatus();loadHealth();}
}
function startCookieLoginPolling(){
  stopPolling("cookieLogin");
  startPolling("cookieLogin",async()=>{
    try{
      const data=await api("/api/xhs/cookie/login/status");
      renderCookieLoginStatus(data);
      if(data.terminal){
        stopPolling("cookieLogin");
        if(data.status==="completed")toast("小红书Cookie已通过浏览器登录自动保存");
        else toast(data.message,true);
      }
    }catch(e){stopPolling("cookieLogin");toast(e.message,true);$("#xhs-cookie-login").disabled=false;}
  },2000);
}
// ---- 采集/发布账号池 ----
let loginAccountCache=null;
function loginAccountOption(item){
  const roles=Array.isArray(item.roles)?item.roles:[];
  const suffix=roles.includes("collection")&&roles.includes("publish")?" · 双角色":roles.includes("collection")?" · 采集":" · 发布";
  const updated=String(item.updated_at||"").slice(5,10).replace("-","/");
  const dateMark=updated?` · ${updated}`:"";
  return `<option value="${escapeAttr(item.key||"")}">${escapeHtml(item.display_name||"未命名账号")}${suffix}${dateMark}</option>`;
}
async function loadLoginAccounts(){
  let data;
  try{
    data=await viewApi("/api/login-accounts");
  }catch(error){
    // 账号列表拉不到时不要抛到调用点：写清提示并返回 null，页面其余部分照常可用。
    if(isViewCancelled(error))return null;
    const hint=$("#login-account-hint");
    if(hint)hint.textContent=`登录账号读取失败（${error.path||"/api/login-accounts"}）：${error.detail||error.message}`;
    toast(`登录账号读取失败：${error.message}`,true);
    return null;
  }
  loginAccountCache=data;
  const items=data.items||[];
  const collection=$("#collection-account-select");
  const publish=$("#publish-account-select");
  if(collection){
    collection.innerHTML='<option value="">默认采集 Cookie</option>'+items.filter(item=>(item.roles||[]).includes("collection")).map(loginAccountOption).join("");
    if(data.collection_key)collection.value=data.collection_key;
  }
  if(publish){
    publish.innerHTML='<option value="">发布时再选择</option>'+items.filter(item=>(item.roles||[]).includes("publish")).map(loginAccountOption).join("");
    if(data.publish_key)publish.value=data.publish_key;
  }
  const hint=$("#login-account-hint");
  if(hint){
    const current=data.collection_label?`采集：${data.collection_label}`:"采集：未设置";
    const pub=data.publish_label?`发布：${data.publish_label}`:"发布：未设置";
    hint.textContent=`${current} · ${pub} · 采集与发布建议使用不同账号，仅做职责隔离。`;
  }
}
async function applyCollectionAccount(){
  const key=$("#collection-account-select")?.value||"";
  if(!key)return toast("请先选择采集账号",true);
  try{
    const data=await api("/api/login-accounts/collection",{method:"PUT",body:JSON.stringify({key})});
    toast(data.message||"采集账号已切换");
    await loadLoginAccounts();loadCookieStatus();
  }catch(error){
    // 失败后按服务端真实状态重拉下拉框，别让界面继续显示一个没在用的账号。
    await loadLoginAccounts();
    const hint=$("#login-account-hint");
    if(hint)hint.textContent=`采集账号切换失败：${error.message}（采集仍在用上一个账号）`;
    toast(`采集账号切换失败：${error.message}`,true);
  }
}
async function applyPublishAccount(){
  const key=$("#publish-account-select")?.value||"";
  if(!key)return toast("请先选择发布账号",true);
  try{
    const data=await api("/api/login-accounts/publish",{method:"PUT",body:JSON.stringify({key})});
    toast(data.message||"默认发布账号已设置");
    await loadLoginAccounts();
  }catch(error){
    await loadLoginAccounts();
    const hint=$("#login-account-hint");
    if(hint)hint.textContent=`发布账号设置失败：${error.message}`;
    toast(`发布账号设置失败：${error.message}`,true);
  }
}
async function addCollectionAccount(){
  const label=window.prompt("给这个采集账号起个名字（用于区分）","采集账号");
  if(!label||!label.trim())return;
  try{
    const data=await api("/api/login-accounts/collection/login",{method:"POST",body:JSON.stringify({label:label.trim()})});
    toast(data.message||"登录浏览器已启动");
    startCollectionLoginPolling();
  }catch(error){
    const hint=$("#login-account-hint");
    if(hint)hint.textContent=`启动登录浏览器失败：${error.message}`;
    toast(`启动登录浏览器失败：${error.message}`,true);
  }
}
function collectionLoginLabel(status){
  return({starting:"正在启动登录浏览器",waiting_login:"等待你在浏览器中登录",login_detected:"已检测到登录",saving_cookie:"正在保存 Cookie",completed:"登录完成",failed:"登录失败",timeout:"等待登录超时"})[status]||status;
}
function startCollectionLoginPolling(){
  stopPolling("collectionLogin");
  const hint=$("#login-account-hint");
  startPolling("collectionLogin",async()=>{
    try{
      const data=await api("/api/login-accounts/collection/login/status");
      if(hint)hint.textContent=collectionLoginLabel(data.status)+(data.account_label?` · ${data.account_label}`:"");
      if(!data.terminal)return;
      stopPolling("collectionLogin");
      let result=data;
      if(data.status==="completed"){
        try{
          result=await api("/api/login-accounts/collection/login/confirm",{method:"POST",body:"{}"});
        }catch(error){
          toast(`采集账号保存失败：${error.message}`,true);
          return;
        }
      }
      if(result.activated){
        toast("采集账号已保存并切换");
        await loadLoginAccounts();loadCookieStatus();loadHealth();
      }else{
        toast(result.message||"采集账号登录未完成",true);
      }
    }catch(e){stopPolling("collectionLogin");toast(e.message,true);}
  },2000);
}
$("#collection-account-apply")?.addEventListener("click",()=>applyCollectionAccount().catch(e=>toast(e.message,true)));
$("#publish-account-apply")?.addEventListener("click",()=>applyPublishAccount().catch(e=>toast(e.message,true)));
$("#collection-account-add")?.addEventListener("click",()=>addCollectionAccount().catch(e=>toast(e.message,true)));
loadLoginAccounts().catch(()=>{});
// 在showView中添加signals视图的Cookie加载
const _origShowView=showView;
showView=function(name){
  _origShowView(name);
  if(name==="signals"){loadCookieStatus();loadLoginAccounts().catch(()=>{});}
};













