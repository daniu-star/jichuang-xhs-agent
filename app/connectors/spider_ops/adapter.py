"""SpiderXhsAdapter 组装类与单例。"""

from __future__ import annotations

from app.connectors.spider_ops.capability import CapabilityMixin
from app.connectors.spider_ops.client import ClientMixin
from app.connectors.spider_ops.notes import NotesMixin
from app.connectors.spider_ops.users import UsersMixin

class SpiderXhsAdapter(CapabilityMixin, ClientMixin, NotesMixin, UsersMixin):
    """Spider_XHS 的窄适配层；主业务不依赖其内部签名实现。

    只读边界：这里只做搜索、读公开笔记、读公开账号资料；
    不 import 任何发布模块，也不提供发布入口。
    """

spider_xhs = SpiderXhsAdapter()
