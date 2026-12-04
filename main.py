import asyncio
import json
import random
import time
from datetime import datetime, timedelta
from pathlib import Path

from astrbot.api import logger
from astrbot.api.event import AstrMessageEvent, MessageChain, filter
from astrbot.api.message_components import Image
from astrbot.api.star import Context, Star, StarTools, register


@register("astrbot_plugin_fart_battle", "小仙", "放屁大作战：随机放屁播报与群聊互动小游戏", "2.4.12")
class FartBattlePlugin(Star):
    FARTS = [
        ("闷声屁", "悄无声息地释放，目标后知后觉", "🤫"),
        ("核弹屁", "威力惊人，空气瞬间进入警戒状态", "☢️"),
        ("水煮蛋屁", "硫磺气息弥漫，令人怀疑厨房出了事故", "🥚"),
        ("彩虹屁", "闻起来不臭，反而获得一阵莫名其妙的夸奖", "🌈"),
        ("连环屁", "一波未平一波又起，根本不给空气喘息", "💨"),
        ("冰镇屁", "冷空气席卷全场，目标当场打了个寒颤", "🧊"),
        ("辣椒屁", "辛辣气息直冲天灵盖，目标被熏得眼含热泪", "🌶️"),
        ("量子屁", "仿佛同时出现在所有地方，目标无法判断来源", "🌀"),
        ("社死屁", "声音响彻群聊，目标获得全场注目礼", "📢"),
        ("隐形屁", "没有声音也没有预兆，目标突然陷入沉思", "👻"),
        ("生化屁", "危险等级飙升，建议暂时撤离现场", "☣️"),
        ("治愈屁", "奇怪的是，目标闻完反而精神一振", "💗"),
        ("龙卷风屁", "气流形成小型旋风，目标被吹得晕头转向", "🌪️"),
        ("究极混合屁", "多种气味混合，无法用人类语言描述", "💥"),
        ("空包屁", "气势十足，结果什么也没发生", "🫧"),
        ("全宇宙最响最臭的超级无敌螺旋屁", "声波突破大气层，臭气横跨星系，时空管理局紧急发布空气污染警报！", "🪐💥"),
        ("臭鸡蛋屁", "带有明显的硫化氢气味，常被形容为臭鸡蛋味", "🥚"),
        ("酸臭屁", "气味偏酸馊，闻起来令人不适", "😖"),
        ("无味屁", "几乎没有明显气味", "🌬️"),
        ("长屁", "释放时间较长，声音持续不断", "〰️"),
        ("短促屁", "释放时间很短，声音干脆", "💥"),
    ]

    BONUS_EVENTS = [
        ('屁云倒灌', '屁云突然倒着灌进群聊，气象台拒绝解释。', 'multi'),
        ('臭气龙卷风', '一股迷你龙卷风卷走了群里的最后一丝清新空气。', 'multi'),
        ('屁味泥石流', '山坡上的臭气泥浆一路冲进群聊。', 'multi'),
        ('臭气海啸', '巨型臭气浪拍向岸边，防臭研究所拉响警报。', 'multi'),
        ('酸雨警报', '天空落下了酸馊味雨滴，伞已经来不及了。', 'multi'),
        ('火山喷屁', '沉睡的屁火山突然喷发，附近群友遭到波及。', 'multi'),
        ('极地屁寒潮', '零下气流夹带着奇怪气味席卷全群。', 'multi'),
        ('沙尘屁暴', '空气中全是细小的屁尘，能见度降到零。', 'multi'),
        ('臭氧层破洞', '臭气冲破了防护层，群聊进入紧急状态。', 'multi'),
        ('屁云雷暴', '雷声轰鸣，随后一阵屁雨倾盆而下。', 'multi'),
        ('群聊停电事故', '全群突然停电，摸黑行动的倒霉蛋被精准锁定。', 'hit'),
        ('电梯故障', '电梯停在了最不该停的楼层，里面空气异常复杂。', 'hit'),
        ('厕所排队危机', '公共厕所突然排起长龙，最急的人被命运点名。', 'hit'),
        ('空调反向循环', '空调把所有空气循环了一遍，结果越吹越不对劲。', 'multi'),
        ('通风系统罢工', '通风系统宣布今天拒绝工作，随机几人首当其冲。', 'multi'),
        ('自动门夹屁', '自动门识别到了不明气流，夹住了一个倒霉蛋。', 'hit'),
        ('传送阵错位', '传送阵把某位群友送进了臭气储藏室。', 'hit'),
        ('重力失控', '重力突然反转，几位群友连同屁云一起飘了起来。', 'multi'),
        ('时空裂缝', '时空裂缝吐出一团来自昨天的陈年臭气。', 'multi'),
        ('服务器过热', '群聊服务器温度过高，随机用户被系统甩锅。', 'hit'),
        ('倒霉蛋抽签', '命运抽签结果出炉：有人今天不太走运。', 'hit'),
        ('反向幸运日', '幸运女神今天走错门，抽中的人获得特殊待遇。', 'coin'),
        ('随机背锅大会', '系统需要一位负责人，随机抽人背锅。', 'hit'),
        ('空气质量背刺', '空气质量检测器突然报警，并指出几个可疑目标。', 'multi'),
        ('群聊盲盒', '盲盒里不是惊喜，是一份浓缩臭气体验。', 'mix'),
        ('命运转盘', '转盘停下了，中奖者将接受随机命运安排。', 'mix'),
        ('神秘快递', '一份没有寄件人的包裹被送到了群里。', 'mix'),
        ('天降罚单', '空气管理局开出几张离谱罚单，收件人随机。', 'coin'),
        ('倒霉传染', '倒霉情绪开始传染，几位群友被选中。', 'multi'),
        ('欧皇试炼', '欧皇试炼开启，有人获得奖励，也有人被屁追着跑。', 'mix'),
        ('屁币红包雨', '一阵屁币红包从天而降，手快有手慢无。', 'coin'),
        ('清新空气补贴', '环保部门发放补贴，随机群友获得屁币。', 'coin'),
        ('防臭面罩补给', '防臭研究所补充库存，随机群友领取限时面罩。', 'immunity'),
        ('黄金马桶奖', '本群黄金马桶奖揭晓，获奖者领取奖金。', 'coin'),
        ('屁币税务返还', '税务系统发现多收了屁币，决定随机退税。', 'coin'),
        ('神秘赞助商', '神秘赞助商看中了本群的空气质量，发放赞助金。', 'coin'),
        ('幸运护盾', '幸运护盾落在几位群友手中，可抵挡后续攻击。', 'immunity'),
        ('七日防臭险', '保险公司推出七日防臭险，抽中者获得限时保障。', 'immunity'),
        ('补给箱空投', '补给箱落地，里面装着屁币和防臭装备。', 'mix'),
        ('年度清洁奖', '清洁委员会颁发奖金，感谢大家忍受了这一切。', 'coin'),
        ('身份互换', '两位群友临时交换身份，系统顺便随机制造一点混乱。', 'mix'),
        ('屁王挑战赛', '挑战赛开始，随机选手接受一轮屁运考验。', 'multi'),
        ('静音挑战', '全场进入静音挑战，系统偏偏点名了几位选手。', 'multi'),
        ('憋气大赛', '憋气比赛开始，裁判随机抽取参赛者。', 'multi'),
        ('闻味识屁', '鉴定师需要现场样本，随机群友被选为样本提供者。', 'hit'),
        ('空气质检员', '质检员上岗，抽查几位群友的周围空气。', 'multi'),
        ('屁味接力赛', '接力棒传递失败，几位选手被臭气追上。', 'multi'),
        ('随机幸运观众', '节目组从观众席抽出一位幸运观众，送上特别体验。', 'mix'),
        ('群聊颁奖彩排', '颁奖典礼提前彩排，随机选手先接受一次考验。', 'hit'),
        ('防臭知识竞答', '答题现场出现意外，几位选手被臭气干扰。', 'multi'),
        ('外星快递签收', '外星快递员要求签收，随机群友成为收件人。', 'hit'),
        ('马桶星球来信', '马桶星球发来外交信函，附赠一场臭气访问。', 'multi'),
        ('屁精灵恶作剧', '屁精灵偷偷施法，随机几人中招。', 'multi'),
        ('魔法阵失控', '魔法阵画歪了，随机目标被卷入法术效果。', 'multi'),
        ('召唤术失败', '召唤仪式失败，召唤来的不是神兽而是臭气。', 'multi'),
        ('史莱姆屁团', '一团绿色史莱姆在群里弹来弹去，黏上几位群友。', 'multi'),
        ('时光机故障', '时光机把一团古早屁味带回了现在。', 'multi'),
        ('平行宇宙来客', '平行宇宙的群友来访，顺手留下了奇怪礼物。', 'mix'),
        ('龙族喷息', '龙族路过群聊，喷出一阵灼热气流。', 'multi'),
        ('魔王的恶作剧', '魔王给群聊下了个小诅咒，随机几人倒霉。', 'multi'),
        ('全群空气封印', '空气被封印，随机几位群友负责解除封印。', 'multi'),
        ('屁味反弹墙', '反弹墙突然启动，随机目标被自己的臭气追上。', 'multi'),
        ('臭气分身术', '臭气分裂成数个分身，同时追击不同目标。', 'multi'),
        ('屁云追踪导弹', '追踪导弹锁定目标，几位群友无处可逃。', 'multi'),
        ('马桶警察查房', '马桶警察突击检查，随机抽查几位群友。', 'multi'),
        ('空气污染罚款', '污染罚单正式送达，几位群友需要缴纳屁币。', 'coin'),
        ('紧急净化行动', '净化小队发放补给，随机群友获得防臭面罩。', 'immunity'),
        ('反臭气结界', '结界师随机给几位群友套上七日防护结界。', 'immunity'),
        ('臭气浓度爆表', '仪表盘爆表，随机几位群友成为现场样本。', 'multi'),
        ('最终屁审判', '屁界法庭宣判，随机被告接受终极屁运。', 'mix'),
    ]

    def __init__(self, context: Context, config=None):
        super().__init__(context)
        self.config = config if config is not None else {}
        self.data_dir = StarTools.get_data_dir("astrbot_plugin_fart_battle")
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.data_file = self.data_dir / "fart_state.json"
        self.state = self._load()
        self._bots = {}
        self._bot_ids = set()
        self._umos = {}
        # 每个已连接机器人实例对应的平台 UMO 前缀，用于向尚未触发过插件的群主动发送。
        self._bot_sources = {}
        self._scheduler_task = None
        self._last_hour_slot = ""
        self._last_event_minute = ""
        self._last_event_discovery_slot = ""

    def _load(self):
        try:
            if self.data_file.exists():
                data = json.loads(self.data_file.read_text(encoding="utf-8"))
                if isinstance(data, dict):
                    data.setdefault("groups", {})
                    data.setdefault("cooldowns", {})
                    return data
        except Exception as exc:
            logger.warning("放屁大作战读取数据失败，将创建新数据：%s", exc)
        return {"groups": {}, "cooldowns": {}}

    def _save(self):
        tmp = self.data_file.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.state, ensure_ascii=False, indent=2), encoding="utf-8")
        tmp.replace(self.data_file)

    @staticmethod
    def _gid(event):
        try:
            return str(event.get_group_id() or "")
        except Exception:
            return ""

    @staticmethod
    def _uid(event):
        try:
            return str(event.get_sender_id() or "")
        except Exception:
            return ""

    @staticmethod
    def _name(event):
        try:
            return str(event.get_sender_name() or event.get_sender_id() or "神秘群友")
        except Exception:
            return "神秘群友"

    def _group(self, gid):
        group = self.state.setdefault("groups", {}).setdefault(
            str(gid), {"users": {}, "broadcast_enabled": True, "session_umo": ""}
        )
        group.setdefault("weekly_news_date", "")
        group.setdefault("monthly_news_date", "")
        group.setdefault("last_daily_award", "")
        group.setdefault("case", None)
        group.setdefault("daily_immunity_date", "")
        group.setdefault("daily_immunity_user_id", "")
        group.setdefault("daily_immunity_user_name", "")
        # 兼容旧版本：旧 broadcast_enabled 只迁移为整点随机放屁开关。
        if "hourly_broadcast_enabled" not in group:
            group["hourly_broadcast_enabled"] = bool(group.get("broadcast_enabled", True))
        group.pop("broadcast_enabled", None)
        return group

    @staticmethod
    def _prune_immunity(user):
        now = int(time.time())
        lots = user.setdefault("immunity_lots", [])
        user["immunity_lots"] = [lot for lot in lots if isinstance(lot, dict) and int(lot.get("expires_at", 0)) > now and int(lot.get("count", 0)) > 0]

    def _immunity_count(self, user):
        self._prune_immunity(user)
        permanent = max(0, int(user.get("immunity_charges", 0)))
        timed = sum(int(lot.get("count", 0)) for lot in user.get("immunity_lots", []))
        return permanent + timed

    def _grant_immunity(self, user, count=1, days=7):
        count = max(1, int(count))
        expires = int(time.time()) + int(days) * 86400
        user.setdefault("immunity_lots", []).append({"count": count, "expires_at": expires})
        return self._immunity_count(user)

    def _consume_immunity(self, user):
        self._prune_immunity(user)
        # 先消耗最早过期的限时次数，再消耗旧版本遗留的永久次数。
        lots = sorted(user.get("immunity_lots", []), key=lambda lot: int(lot.get("expires_at", 0)))
        for lot in lots:
            if int(lot.get("count", 0)) > 0:
                lot["count"] = int(lot["count"]) - 1
                user["immunity_lots"] = [lot for lot in lots if int(lot.get("count", 0)) > 0]
                return True
        if int(user.get("immunity_charges", 0)) > 0:
            user["immunity_charges"] = int(user.get("immunity_charges", 0)) - 1
            return True
        return False

    def _user(self, gid, uid, name=None):
        users = self._group(gid).setdefault("users", {})
        user = users.setdefault(str(uid), {
            "name": name or f"群友{str(uid)[-4:]}",
            "got_farts": 0, "fart_types": {}, "dealt_farts": 0, "last_hit": 0, "daily_hits": {}, "coins": 0, "unlocked_titles": [], "equipped_title": "", "immunity_charges": 0
        })
        if name:
            user["name"] = str(name)
        user.setdefault("got_farts", 0)
        user.setdefault("fart_types", {})
        user.setdefault("dealt_farts", 0)
        user.setdefault("daily_hits", {})
        user.setdefault("coins", 0)
        user.setdefault("unlocked_titles", [])
        user.setdefault("equipped_title", "")
        user.setdefault("immunity_charges", 0)
        user.setdefault("immunity_lots", [])
        self._prune_immunity(user)
        return user

    @staticmethod
    def _is_group_owner(event):
        """仅接受明确标记为群主的发送者；管理员和普通成员均不能关闭播报。"""
        candidates = []
        for key in ("sender", "sender_role", "role", "raw_event", "event"):
            try:
                value = event.get_extra(key)
                if value is not None:
                    candidates.append(value)
            except Exception:
                pass
        for method_name in ("get_sender_role", "get_role"):
            try:
                method = getattr(event, method_name, None)
                if callable(method):
                    value = method()
                    if value is not None:
                        candidates.append(value)
            except Exception:
                pass
        for obj in (event, getattr(event, "message_obj", None)):
            if obj is None:
                continue
            for attr in ("sender", "raw_event", "event", "raw_message"):
                try:
                    value = getattr(obj, attr, None)
                    if value is not None:
                        candidates.append(value)
                except Exception:
                    pass

        def is_owner(value):
            if isinstance(value, str):
                return value.strip().lower() in ("owner", "群主", "group_owner")
            if isinstance(value, dict):
                role = value.get("role") or value.get("群身份") or value.get("权限")
                if is_owner(role):
                    return True
                return any(is_owner(value[key]) for key in ("sender", "data", "raw_event", "event") if key in value)
            role = getattr(value, "role", None)
            if role is not None and is_owner(role):
                return True
            return False

        return any(is_owner(item) for item in candidates)

    @staticmethod
    def _result(event, text):
        value = str(text)
        if "\n" in value and not (value.startswith("\u200b") and value.endswith("\u200b")):
            value = FartBattlePlugin._pretty_lines(value.split("\n"))
        return event.plain_result(value)

    @staticmethod
    def _pretty_lines(lines):
        """按参考插件的方式保护 QQ 单条消息中的真实换行。"""
        normalized = []
        for line in lines:
            value = str(line).replace("\r\n", "\n").replace("\r", "\n").strip()
            normalized.append(value)
        while normalized and not normalized[-1]:
            normalized.pop()
        return "\u200b" + "\n".join(normalized) + "\u200b"

    def _event_hit_detail(self, user, result):
        """从单次放屁结算中提取具体屁种与效果，供随机事件名单逐人展示。"""
        raw = str(result).replace("\u200b", "")
        fart_name = "未知屁种"
        effect = "已受到屁攻击"
        blocked = "臭气防御成功" in raw
        for line in raw.splitlines():
            line = line.strip()
            if line.startswith("💥 命中屁种："):
                fart_name = line.split("：", 1)[1].strip()
            elif line.startswith("📜 效果描述："):
                effect = line.split("：", 1)[1].strip()
        name = self._display_name(user)
        if blocked:
            return f"{name}：免疫抵挡"
        return f"{name}：{fart_name}（{effect}）"

    @staticmethod
    def _compact_event_lines(lines, max_lines=7, max_chars=240, line_chars=52):
        """压缩事件说明；明确标记的群友名单不可截断、不可省略。"""
        compact = []
        for item in lines:
            for raw in str(item).replace("\u200b", "").replace("\r", "\n").split("\n"):
                value = " ".join(raw.split()).strip()
                if not value:
                    continue
                is_name_list = value.startswith(("👥 波及群友：", "👥 中招详情：", "👥 获得奖励：", "👥 获得免疫：", "🎯 附赠命中：", "🎯 中招详情："))
                if len(value) > line_chars and not is_name_list:
                    value = value[:line_chars - 1] + "…"
                compact.append((value, is_name_list))
        if not compact:
            return ["🎲 随机事件已触发"]

        # 名单行优先保留；即使名单较长，也允许突破字数上限，绝不隐藏受影响成员。
        required = [value for value, required in compact if required]
        optional = [value for value, required in compact if not required]
        result = []
        used = 0
        for value in optional:
            if len(result) >= max_lines or used + len(value) + (1 if result else 0) > max_chars:
                continue
            result.append(value)
            used += len(value) + (1 if len(result) > 1 else 0)
        result.extend(required)
        if len(result) > max_lines or sum(map(len, result)) + len(result) - 1 > max_chars:
            result = result[:max(0, max_lines - len(required))] + required
        return result

    @staticmethod
    async def _send_formatted(event, text):
        """参考鼻屎插件：通过 MessageChain 直接发送单条多行消息。"""
        chain = MessageChain().message(str(text))
        await event.send(chain)

    @staticmethod
    def _truthy_flag(value):
        if isinstance(value, bool):
            return value
        if isinstance(value, (int, float)):
            return value != 0
        return str(value).strip().lower() in ("1", "true", "yes", "on")

    @classmethod
    def _member_is_bot(cls, member):
        """识别 OneBot/适配器成员资料中明确标记的机器人账号。"""
        if isinstance(member, dict):
            flags = ("is_bot", "is_robot", "bot", "robot")
            return any(cls._truthy_flag(member.get(key)) for key in flags if key in member)
        return any(
            cls._truthy_flag(getattr(member, key, False))
            for key in ("is_bot", "is_robot", "bot", "robot")
            if hasattr(member, key)
        )

    def _remember_bot_id(self, value):
        if value is not None and str(value).strip():
            self._bot_ids.add(str(value).strip())

    def _is_known_bot_id(self, uid):
        return str(uid) in self._bot_ids

    async def _pick_member(self, gid, exclude_id=None):
        bot = self._bots.get(str(gid))
        group_value = int(gid) if str(gid).isdigit() else gid
        members = None
        if bot is not None:
            api = getattr(bot, "api", None)
            callers = [
                (getattr(api, "call_action", None), "api"),
                (getattr(bot, "call_action", None), "bot"),
            ]
            for caller, label in callers:
                if not callable(caller):
                    continue
                for kwargs in ({"group_id": group_value, "no_cache": True},
                               {"group_id": group_value}):
                    try:
                        result = caller("get_group_member_list", **kwargs)
                        if hasattr(result, "__await__"):
                            result = await asyncio.wait_for(result, timeout=8)
                        if isinstance(result, dict):
                            result = result.get("data", result.get("members", result.get("result")))
                        if isinstance(result, (list, tuple)) and result:
                            members = result
                            break
                    except Exception as exc:
                        logger.debug("放屁大作战获取群成员失败（%s）：%s", label, exc)
                if members:
                    break

        candidates = {}
        excluded_ids = ({str(x) for x in exclude_id} if isinstance(exclude_id, (list, tuple, set))
                        else ({str(exclude_id)} if exclude_id is not None else set()))
        flagged_bot_ids = set()
        for member in members or []:
            if isinstance(member, dict):
                uid = member.get("user_id", member.get("qq", member.get("id")))
                name = member.get("card") or member.get("nickname") or member.get("name")
            else:
                uid = getattr(member, "user_id", getattr(member, "qq", None))
                name = getattr(member, "card", None) or getattr(member, "nickname", None)
            if self._member_is_bot(member):
                if uid is not None:
                    flagged_bot_ids.add(str(uid))
                continue
            if uid is not None and str(uid) not in excluded_ids and not self._is_known_bot_id(uid):
                candidates[str(uid)] = str(name or f"群友{str(uid)[-4:]}")
        # 成员列表 API 不可用时，从已在群内发过消息/玩过游戏的人中选；已知机器人一律排除。
        for uid, item in self._group(gid).get("users", {}).items():
            if (str(uid) not in excluded_ids and str(uid) not in flagged_bot_ids
                    and not self._is_known_bot_id(uid) and not item.get("is_bot", False)):
                candidates.setdefault(str(uid), str(item.get("name") or f"群友{str(uid)[-4:]}"))
        if not candidates:
            return None
        return random.choice(list(candidates.items()))

    @filter.event_message_type(filter.EventMessageType.GROUP_MESSAGE)
    async def _remember_group(self, event: AstrMessageEvent):
        gid = self._gid(event)
        if not gid:
            return
        bot = getattr(event, "bot", None)
        umo = getattr(event, "unified_msg_origin", None)
        try:
            self._remember_bot_id(event.get_self_id())
        except Exception:
            pass
        if bot is not None:
            self._bots[gid] = bot
            for attr in ("self_id", "bot_id", "uin", "account_id"):
                self._remember_bot_id(getattr(bot, attr, None))
        if umo:
            umo = str(umo)
            self._umos[gid] = umo
            if bot is not None:
                parts = umo.split(":")
                if len(parts) >= 3:
                    self._bot_sources[id(bot)] = {"bot": bot, "prefix": ":".join(parts[:-1])}
            group = self._group(gid)
            if group.get("session_umo") != umo:
                group["session_umo"] = umo
                self._save()
        sender_id = self._uid(event)
        if sender_id and not self._is_known_bot_id(sender_id):
            self._user(gid, sender_id, self._name(event))
        self._save()

    async def _send_group(self, gid, text, target_id=None):
        """优先通过该群对应的 OneBot 客户端直发，失败再回退 AstrBot UMO。"""
        gid = str(gid)
        group = self._group(gid)
        group_value = int(gid) if gid.isdigit() else gid
        bot = self._bots.get(gid)
        api = getattr(bot, "api", None) if bot is not None else None
        callers = [getattr(api, "call_action", None), getattr(bot, "call_action", None)]
        direct_errors = []
        for caller in callers:
            if not callable(caller):
                continue
            try:
                result = caller("send_group_msg", group_id=group_value, message=str(text))
                if hasattr(result, "__await__"):
                    result = await asyncio.wait_for(result, timeout=12)
                if isinstance(result, dict):
                    retcode = result.get("retcode")
                    status = str(result.get("status", "")).lower()
                    if (retcode is not None and int(retcode) != 0) or status in ("failed", "error"):
                        raise RuntimeError(f"OneBot 返回失败：{result}")
                if result is False:
                    raise RuntimeError("OneBot send_group_msg 返回 False")
                logger.info("群 %s 随机/定时消息已通过 OneBot 客户端发送", gid)
                return
            except Exception as exc:
                direct_errors.append(str(exc))
                logger.warning("群 %s OneBot 直发失败，尝试下一个发送通道：%s", gid, exc)

        umo = self._umos.get(gid) or group.get("session_umo")
        if not umo:
            for source in self._bot_sources.values():
                prefix = source.get("prefix")
                if prefix:
                    umo = f"{prefix}:{gid}"
                    break
        if umo:
            sender = getattr(self.context, "send_message", None)
            if callable(sender):
                chain = MessageChain().message(str(text))
                result = sender(umo, chain)
                if hasattr(result, "__await__"):
                    result = await asyncio.wait_for(result, timeout=12)
                if result is not False:
                    logger.info("群 %s 消息已通过 AstrBot UMO 发送", gid)
                    return
        detail = "; ".join(direct_errors) or "没有可用的 OneBot 直发接口"
        raise RuntimeError(f"群 {gid} 所有发送通道均失败；UMO={umo!r}；OneBot={detail}")

    def _new_fart(self):
        name, effect, emoji = random.choice(self.FARTS)
        return name, effect, emoji

    TITLES = {
        "屁界新人": "累计中屁 1 次",
        "初级屁民": "累计中屁 10 次",
        "屁界熟人": "累计中屁 30 次",
        "屁界传奇": "累计中屁 100 次",
        "屁神候补": "累计中屁 200 次",
        "臭气收藏家": "收集到 5 种不同屁",
        "屁种博士": "收集全部屁种",
        "空包弹之王": "累计中空包屁 5 次",
        "螺旋屁受害者": "中招超级无敌螺旋屁",
        "生化灾难源": "累计主动发动放屁 20 次",
        "人类空气净化器": "累计中治愈屁 5 次",
        "宇宙臭气始祖": "触发屁神降临隐藏事件",
        "今日屁王": "获得每日屁王第一名",
        "推理大师": "成功找出幕后放屁犯",
        "神秘幸运儿": "从神秘屁罐开出稀有奖励",
        "臭气免疫者": "获得防臭面罩并成功抵挡一次放屁",
        "屁界爆破专家": "在屁界大爆炸事件中幸存",
        "实验事故幸存者": "遭遇神秘实验事故",
        "天降屁灾幸存者": "遭遇天降屁灾事件",
        "外星屁文明目击者": "遭遇外星屁文明入侵事件",
        "月度屁王": "获得月度屁界排行榜第一名",
    }

    def _award_title(self, user, title):
        titles = user.setdefault("unlocked_titles", [])
        if title in self.TITLES and title not in titles:
            titles.append(title)
            return True
        return False

    def _refresh_titles(self, user):
        hits = int(user.get("got_farts", 0))
        types = user.get("fart_types", {})
        unique = sum(1 for value in types.values() if int(value) > 0)
        if hits >= 1: self._award_title(user, "屁界新人")
        if hits >= 10: self._award_title(user, "初级屁民")
        if hits >= 30: self._award_title(user, "屁界熟人")
        if hits >= 100: self._award_title(user, "屁界传奇")
        if hits >= 200: self._award_title(user, "屁神候补")
        if unique >= 5: self._award_title(user, "臭气收藏家")
        if unique >= len(self.FARTS): self._award_title(user, "屁种博士")
        if int(types.get("空包屁", 0)) >= 5: self._award_title(user, "空包弹之王")
        if int(types.get("全宇宙最响最臭的超级无敌螺旋屁", 0)) >= 1: self._award_title(user, "螺旋屁受害者")
        if int(user.get("dealt_farts", 0)) >= 20: self._award_title(user, "生化灾难源")
        if int(types.get("治愈屁", 0)) >= 5: self._award_title(user, "人类空气净化器")

    def _display_name(self, user):
        name = str(user.get("name") or "神秘群友")
        title = str(user.get("equipped_title") or "")
        return f"「{title}」{name}" if title else name

    @staticmethod
    def _event_text(event):
        chunks = []
        try:
            for seg in event.get_messages() or []:
                data = getattr(seg, "data", None)
                if isinstance(data, dict) and data.get("text"):
                    chunks.append(str(data["text"]))
                elif getattr(seg, "type", None) == "text":
                    chunks.append(str(data or ""))
        except Exception:
            pass
        if not chunks:
            try:
                return str(event.get_message_str() or "")
            except Exception:
                return ""
        return " ".join(chunks).strip()

    @classmethod
    def _at_targets(cls, event):
        """兼容 AstrBot MessageSegment、字典段及 OneBot CQ 原始消息的 @ 提取。"""
        found = []

        def add(value):
            if value is None:
                return
            value = str(value).strip()
            if not value or value.lower() in ("all", "0", "none", "null"):
                return
            if value not in found:
                found.append(value)

        def seg_type(seg):
            typ = getattr(seg, "type", None)
            if isinstance(seg, dict):
                typ = seg.get("type", typ)
            return str(getattr(typ, "value", typ) or "").lower().split(".")[-1]

        def seg_data(seg):
            data = getattr(seg, "data", None)
            if isinstance(seg, dict):
                data = seg.get("data", data)
            return data

        def inspect(seg):
            typ = seg_type(seg)
            if typ != "at" and not typ.endswith("_at"):
                return
            data = seg_data(seg)
            if isinstance(data, dict):
                for key in ("qq", "user_id", "id", "target"):
                    if data.get(key) is not None:
                        add(data.get(key))
                        return
            elif data is not None:
                add(data)
            else:
                for key in ("qq", "user_id", "id", "target"):
                    value = getattr(seg, key, None)
                    if value is not None:
                        add(value)
                        return

        try:
            for seg in list(event.get_messages() or []):
                inspect(seg)
        except Exception:
            logger.exception("放屁大作战读取 @ 消息段失败")

        # 兼容适配器只暴露 CQ 码/字符串的情况。
        import re
        raw_values = []
        for obj in (getattr(event, "message_obj", None), event):
            if obj is None:
                continue
            for attr in ("raw_message", "message_str"):
                value = getattr(obj, attr, None)
                if isinstance(value, str) and value:
                    raw_values.append(value)
        try:
            value = event.get_message_str()
            if isinstance(value, str) and value:
                raw_values.append(value)
        except Exception:
            pass
        for raw in raw_values:
            for match in re.finditer(r"\[CQ:at,\s*(?:qq|user_id)=(\d+)\]", raw, re.I):
                add(match.group(1))
            for match in re.finditer(r"\[At:(\d+)\]", raw, re.I):
                add(match.group(1))

        # 前置唤醒 @ 机器人不能被误认为放屁目标。
        bot_ids = set()
        for getter_name in ("get_self_id", "get_bot_id"):
            getter = getattr(event, getter_name, None)
            if callable(getter):
                try:
                    value = getter()
                    if value is not None:
                        bot_ids.add(str(value))
                except Exception:
                    pass
        bot = getattr(event, "bot", None)
        for attr in ("self_id", "bot_id", "id", "uin", "account_id"):
            value = getattr(bot, attr, None) if bot is not None else None
            if value is not None:
                bot_ids.add(str(value))
        try:
            platform = event.get_platform()
            for attr in ("self_id", "bot_id", "id", "uin"):
                value = getattr(platform, attr, None) if platform is not None else None
                if value is not None:
                    bot_ids.add(str(value))
            getter = getattr(platform, "get_self_id", None)
            if callable(getter):
                value = getter()
                if value is not None:
                    bot_ids.add(str(value))
        except Exception:
            pass
        return [uid for uid in found if uid not in bot_ids]

    def _command_arg(self, event, command):
        raw = self._event_text(event)
        return raw.replace(command, "", 1).strip()

    async def _member_name_by_id(self, event, gid, target_id):
        """优先从缓存/群成员资料取得 @ 目标昵称，不随机抽取成员来碰运气。"""
        cached = self._group(gid).get("users", {}).get(str(target_id), {})
        if cached.get("name"):
            return str(cached["name"])
        bot = getattr(event, "bot", None) or self._bots.get(str(gid))
        group_value = int(gid) if str(gid).isdigit() else gid
        user_value = int(target_id) if str(target_id).isdigit() else target_id
        callers = [
            getattr(getattr(bot, "api", None), "call_action", None),
            getattr(bot, "call_action", None),
        ] if bot is not None else []
        for caller in callers:
            if not callable(caller):
                continue
            for kwargs in ({"group_id": group_value, "user_id": user_value},
                           {"group_id": group_value, "user_id": user_value, "no_cache": True}):
                try:
                    result = caller("get_group_member_info", **kwargs)
                    if hasattr(result, "__await__"):
                        result = await asyncio.wait_for(result, timeout=5)
                    if isinstance(result, dict):
                        result = result.get("data", result.get("result", result))
                    if isinstance(result, dict):
                        name = result.get("card") or result.get("nickname") or result.get("name")
                        if name:
                            return str(name)
                except Exception:
                    continue
        return f"群友{str(target_id)[-4:]}"

    def _ensure_group_stats(self, group):
        group.setdefault("weekly_news_date", "")
        group.setdefault("monthly_news_date", "")
        group.setdefault("last_daily_award", "")
        group.setdefault("case", None)
        group.setdefault("daily_immunity_date", "")
        group.setdefault("daily_immunity_user_id", "")
        group.setdefault("daily_immunity_user_name", "")

    async def _fart_at(self, gid, target_id, target_name, actor_name="空气中的神秘力量", automatic=False):
        user = self._user(gid, target_id, target_name)
        if self._consume_immunity(user):
            self._award_title(user, "臭气免疫者")
            self._save()
            return self._pretty_lines([
                "🛡️【臭气防御成功】", "",
                f"🎯 原定受害者：{self._display_name(user)}",
                "防臭面罩自动启动，成功抵挡了本次屁攻击！",
                f"剩余免疫次数：{self._immunity_count(user)}",
                "本次未计入中屁次数，也没有触发屁币奖励。",
            ])
        fart_name, effect, emoji = self._new_fart()
        user["got_farts"] = int(user.get("got_farts", 0)) + 1
        types = user.setdefault("fart_types", {})
        types[fart_name] = int(types.get(fart_name, 0)) + 1
        user["last_hit"] = int(time.time())
        user["coins"] = int(user.get("coins", 0)) + 5
        today = datetime.now().strftime("%Y-%m-%d")
        daily = user.setdefault("daily_hits", {})
        daily[today] = int(daily.get(today, 0)) + 1
        self._refresh_titles(user)
        if automatic:
            title = "⏰【整点随机放屁播报】"
            intro = f"本小时的幸运（倒霉）群友是：{self._display_name(user)}！"
        else:
            title = "💨【放屁命中播报】"
            intro = f"{actor_name} 发动了随机放屁攻击，命中了 {self._display_name(user)}！"
        message = self._pretty_lines([
            f"{emoji}{title}", "", intro,
            f"🎯 中招成员：{self._display_name(user)}",
            f"💥 命中屁种：{fart_name}",
            f"📜 效果描述：{effect}",
            f"📊 累计中屁：{user['got_farts']} 次",
            "🪙 获得屁币：+5", "",
            f"空气质量评价：{random.choice(['岌岌可危', '建议开窗通风', '净化器正在加班', '全员保持呼吸暂停（夸张）'])}",
        ])
        self._save()
        return message

    @filter.command("放屁大作战")
    async def menu(self, event: AstrMessageEvent):
        # 参考已验证的鼻屎插件：使用 Image.fromFileSystem 发送真正的图片消息。
        menu_path = Path(__file__).parent / "menu.png"
        if not menu_path.is_file():
            yield self._result(event, "菜单图片文件缺失，请重新安装完整插件 ZIP。")
            return
        yield event.chain_result([Image.fromFileSystem(str(menu_path))])

    @filter.command("随机放屁")
    async def random_fart(self, event: AstrMessageEvent):
        gid, uid, name = self._gid(event), self._uid(event), self._name(event)
        if not gid:
            yield self._result(event, "💨 这个玩法只能在群聊里进行。")
            return
        key = f"{gid}:{uid}"
        now = time.time()
        cooldown = int(self.config.get("manual_cooldown", 30) or 30)
        remain = cooldown - (now - float(self.state.setdefault("cooldowns", {}).get(key, 0)))
        if remain > 0:
            yield self._result(event, f"💨 你的屁腺还在冷却，请等待 {int(remain) + 1} 秒。")
            return
        picked = await self._pick_member(gid, exclude_id=uid)
        if not picked:
            yield self._result(event, "🎲 暂时无法获取其他群成员。请先让其他群友在群里发言，或检查适配器的群成员列表接口。")
            return
        target_id, target_name = picked
        self.state["cooldowns"][key] = now
        actor = self._user(gid, uid, name)
        actor["dealt_farts"] = int(actor.get("dealt_farts", 0)) + 1
        self._refresh_titles(actor)
        message = await self._fart_at(gid, target_id, target_name, name, automatic=False)
        self._save()
        await self._send_formatted(event, message)
        return

    @filter.command("放屁")
    async def fart_target(self, event: AstrMessageEvent):
        gid, uid, name = self._gid(event), self._uid(event), self._name(event)
        if not gid:
            yield self._result(event, "💨 这个玩法只能在群聊里进行。")
            return

        targets = [target for target in self._at_targets(event) if target != uid]
        if not targets:
            await self._send_formatted(event, self._pretty_lines([
                "💨 没有识别到有效的群友 @。",
                "正确用法：放屁 @某人",
                "请使用 QQ 的真实 @ 选择成员，不要只输入昵称文字。",
                "也可以发送「随机放屁」随机抽一名群友。",
            ]))
            return

        target_id = targets[0]
        # 不允许把机器人账号作为攻击目标。
        if self._is_known_bot_id(target_id):
            yield self._result(event, "🤖 机器人不参与中屁抽选，换一位真实群友吧。")
            return
        target_name = await self._member_name_by_id(event, gid, target_id)
        actor = self._user(gid, uid, name)
        actor["dealt_farts"] = int(actor.get("dealt_farts", 0)) + 1
        self._refresh_titles(actor)
        message = await self._fart_at(gid, target_id, target_name, name, automatic=False)
        self._save()
        await self._send_formatted(event, message)
        return

    @filter.command("屁榜")
    async def leaderboard(self, event: AstrMessageEvent):
        gid = self._gid(event)
        if not gid:
            yield self._result(event, "屁榜只能在群里查看。")
            return
        users = self._group(gid).get("users", {})
        ranked = sorted(users.items(), key=lambda x: int(x[1].get("got_farts", 0)), reverse=True)
        if not ranked or int(ranked[0][1].get("got_farts", 0)) == 0:
            yield self._result(event, "🏆 本群暂时还没有中屁记录。")
            return
        lines = ["💨【本群中屁排行榜】", ""]
        for idx, (uid, user) in enumerate(ranked[:10], 1):
            lines.append(f"{idx}. {user.get('name', '神秘群友')}：{user.get('got_farts', 0)} 次")
        # 与参考插件一致：直接发送 MessageChain，不经过 plain_result。
        await self._send_formatted(event, self._pretty_lines(lines))
        return

    @filter.command("放屁播报开")
    async def enable_broadcast(self, event: AstrMessageEvent):
        gid = self._gid(event)
        if not gid:
            yield self._result(event, "请在群聊中设置。")
            return
        self._group(gid)["hourly_broadcast_enabled"] = True
        self._save()
        yield self._result(event, "🔔 本群整点随机放屁播报已开启。其他定时事件和周榜播报不受影响。")

    @filter.command("关播报")
    @filter.command("放屁播报关")
    async def disable_broadcast(self, event: AstrMessageEvent):
        gid = self._gid(event)
        if not gid:
            yield self._result(event, "请在群聊中设置。")
            return
        if not self._is_group_owner(event):
            yield self._result(event, "⛔ 只有本群群主可以关闭整点随机放屁播报。")
            return
        self._group(gid)["hourly_broadcast_enabled"] = False
        self._save()
        yield self._result(event, "🔕 本群整点随机放屁播报已关闭；随机事件、每日免疫者、每日屁王及周榜/月榜播报仍会照常运行。")

    @filter.command("屁种图鉴")
    async def fart_codex(self, event: AstrMessageEvent):
        gid, uid = self._gid(event), self._uid(event)
        if not gid:
            yield self._result(event, "屁种图鉴只能在群里查看。")
            return
        user = self._user(gid, uid, self._name(event))
        types = user.get("fart_types", {})
        lines = ["📖【个人屁种图鉴】", "", f"收集进度：{sum(1 for n,_,_ in self.FARTS if int(types.get(n, 0)) > 0)}/{len(self.FARTS)}", ""]
        for index, (name, effect, emoji) in enumerate(self.FARTS, 1):
            count = int(types.get(name, 0))
            lines.append(f"{'✅' if count else '⬜'} {index:02d}. {emoji}{name}：{count} 次" if count else f"⬜ {index:02d}. {emoji}{name}：未收集")
        await self._send_formatted(event, self._pretty_lines(lines))

    @filter.command("称号")
    async def titles(self, event: AstrMessageEvent):
        gid, uid = self._gid(event), self._uid(event)
        if not gid:
            yield self._result(event, "称号只能在群里查看。")
            return
        user = self._user(gid, uid, self._name(event))
        self._refresh_titles(user)
        unlocked = user.get("unlocked_titles", [])
        equipped = user.get("equipped_title", "")
        lines = ["🏅【称号档案】", "", f"玩家：{user.get('name', self._name(event))}", f"当前佩戴：{equipped or '无'}", f"已解锁：{len(unlocked)}/{len(self.TITLES)}", ""]
        for title, condition in self.TITLES.items():
            if title in unlocked:
                mark = "👑" if title == equipped else "✅"
                lines.append(f"{mark} {title} —— {condition}")
            else:
                lines.append(f"🔒 {title} —— {condition}")
        lines.extend(["", "使用：佩戴称号 称号名称", "卸下：佩戴称号 无"])
        self._save()
        await self._send_formatted(event, self._pretty_lines(lines))

    @filter.command("佩戴称号")
    async def equip_title(self, event: AstrMessageEvent):
        gid, uid = self._gid(event), self._uid(event)
        title = self._command_arg(event, "佩戴称号")
        if not gid or not title:
            yield self._result(event, "用法：佩戴称号 称号名称")
            return
        user = self._user(gid, uid, self._name(event))
        self._refresh_titles(user)
        if title in ("无", "取消", "卸下"):
            user["equipped_title"] = ""
            self._save()
            yield self._result(event, "已卸下称号。")
            return
        if title not in user.get("unlocked_titles", []):
            yield self._result(event, "你还没有解锁这个称号。发送「称号」查看解锁进度。")
            return
        user["equipped_title"] = title
        self._save()
        yield self._result(event, f"🏅 已佩戴称号：{title}")

    @filter.command("屁币")
    async def fart_coins(self, event: AstrMessageEvent):
        gid, uid = self._gid(event), self._uid(event)
        if not gid:
            yield self._result(event, "屁币只能在群里查看。")
            return
        user = self._user(gid, uid, self._name(event))
        yield self._result(event, f"🪙 你的屁币余额：{int(user.get('coins', 0))}\n每次被屁命中可获得 5 枚屁币。")

    @filter.command("神秘屁罐")
    async def mystery_jar(self, event: AstrMessageEvent):
        gid, uid, name = self._gid(event), self._uid(event), self._name(event)
        if not gid:
            yield self._result(event, "神秘屁罐只能在群里开启。")
            return
        user = self._user(gid, uid, name)
        cost = 30
        if int(user.get("coins", 0)) < cost:
            yield self._result(event, f"🪙 开启神秘屁罐需要 {cost} 枚屁币，你目前只有 {int(user.get('coins', 0))} 枚。")
            return
        user["coins"] = int(user.get("coins", 0)) - cost
        rewards = [
            ("屁币返还", "屁币", 20, 30),
            ("臭气小礼包", "屁币", 10, 45),
            ("清新空气补贴", "屁币", 50, 8),
            ("防臭面罩", "immunity", 1, 15),
            ("神秘收藏品", "title", "神秘幸运儿", 2),
        ]
        roll = random.randint(1, 100)
        acc = 0
        chosen = rewards[0]
        for reward in rewards:
            acc += reward[3]
            if roll <= acc:
                chosen = reward
                break
        if chosen[1] == "title":
            if self._award_title(user, chosen[2]):
                result = "🎉 获得隐藏称号：神秘幸运儿！"
            else:
                user["coins"] += 100
                result = "🎉 抽到重复隐藏称号，自动兑换为 100 枚屁币！"
        elif chosen[1] == "immunity":
            self._grant_immunity(user, 1)
            result = f"🛡️ 获得防臭面罩：免疫次数 +1（有效期 7 天，当前 {self._immunity_count(user)} 次）！"
        else:
            amount = random.randint(chosen[2], chosen[2] + 10)
            user["coins"] += amount
            result = f"🪙 获得 {chosen[0]}：+{amount} 屁币！"
        self._refresh_titles(user)
        self._save()
        await self._send_formatted(event, self._pretty_lines(["🎁【神秘屁罐开启结果】", "", f"开启者：{self._display_name(user)}", "消耗：30 屁币", result, f"当前余额：{user['coins']} 屁币"]))

    @filter.command("空气质量")
    async def air_quality(self, event: AstrMessageEvent):
        gid = self._gid(event)
        if not gid:
            yield self._result(event, "空气质量只能在群里查询。")
            return
        today = datetime.now().strftime("%Y-%m-%d")
        total = sum(int(u.get("daily_hits", {}).get(today, 0)) for u in self._group(gid).get("users", {}).values())
        index = min(500, total * 18 + random.randint(0, 25))
        if index < 50: level, advice = "优", "空气清新，适合深呼吸。"
        elif index < 100: level, advice = "良", "有一点点奇怪的味道。"
        elif index < 150: level, advice = "轻度污染", "建议开窗通风。"
        elif index < 200: level, advice = "中度污染", "净化器正在加班。"
        elif index < 300: level, advice = "重度污染", "建议佩戴防毒面具。"
        else: level, advice = "宇宙级污染", "时空管理局已建议全员撤离。"
        await self._send_formatted(event, self._pretty_lines(["🌫️【本群空气质量报告】", "", f"📅 日期：{today}", f"💨 今日累计中屁：{total} 次", f"🧪 空气污染指数：{index} AQI", f"📊 空气质量：{level}", f"💡 建议：{advice}"]))

    @filter.command("屁案调查")
    async def start_case(self, event: AstrMessageEvent):
        gid = self._gid(event)
        if not gid:
            yield self._result(event, "屁案调查只能在群里进行。")
            return
        group = self._group(gid)
        users = [(uid, u) for uid, u in group.get("users", {}).items() if not u.get("is_bot") and not self._is_known_bot_id(uid)]
        if len(users) < 2:
            yield self._result(event, "目前已知群友太少，至少需要两名群友参与过插件互动才能立案。")
            return
        suspects = random.sample(users, min(8, len(users)))
        culprit_id, culprit = random.choice(suspects)
        culprit_name = str(culprit.get("name") or "神秘群友")
        clues = [
            f"线索一：幕后嫌疑人的累计中屁次数为 {int(culprit.get('got_farts', 0))} 次。",
            f"线索二：嫌疑人群昵称长度为 {len(culprit_name)} 个字符。",
        ]
        group["case"] = {"culprit_id": str(culprit_id), "culprit_name": culprit_name, "clues": clues, "suspects": [str(u.get("name") or "神秘群友") for _, u in suspects], "started": time.time(), "tries": 0, "solved": False}
        self._save()
        await self._send_formatted(event, self._pretty_lines([
            "🕵️【神秘屁案正式立案】", "", "案发现场发现了未知臭气残留！",
            "本次嫌疑人名单：" + "、".join(group["case"]["suspects"]),
            *group["case"]["clues"], "", "请发送：猜屁犯 群友昵称",
            "猜中可获得 30 枚屁币和「推理大师」称号。案件限时 30 分钟。",
            "机器人只显示昵称，不会 @任何人。",
        ]))

    @filter.command("猜屁犯")
    async def guess_case(self, event: AstrMessageEvent):
        gid, uid = self._gid(event), self._uid(event)
        guess = self._command_arg(event, "猜屁犯").strip()
        if not gid or not guess:
            yield self._result(event, "用法：猜屁犯 群友昵称")
            return
        group = self._group(gid)
        case = group.get("case")
        if not case or case.get("solved") or time.time() - float(case.get("started", 0)) > 1800:
            group["case"] = None
            self._save()
            yield self._result(event, "当前没有正在进行的屁案。发送「屁案调查」开启新案件。")
            return
        case["tries"] = int(case.get("tries", 0)) + 1
        if guess.casefold() == str(case.get("culprit_name", "")).casefold():
            case["solved"] = True
            user = self._user(gid, uid, self._name(event))
            user["coins"] = int(user.get("coins", 0)) + 30
            self._award_title(user, "推理大师")
            self._save()
            await self._send_formatted(event, self._pretty_lines(["🔎【案件告破】", "", f"真正的幕后放屁犯：{case['culprit_name']}", f"侦探：{self._display_name(user)}", "🎉 奖励：30 枚屁币 +「推理大师」称号", "空气终于恢复了短暂的平静。"]))
        else:
            self._save()
            yield self._result(event, "❌ 推理错误！线索还在，继续调查吧。")

    @filter.command("每周屁界新闻")
    async def weekly_news_command(self, event: AstrMessageEvent):
        gid = self._gid(event)
        if not gid:
            yield self._result(event, "每周屁界新闻只能在群里查看。")
            return
        await self._send_formatted(event, self._weekly_news(gid))

    def _weekly_news(self, gid):
        group = self._group(gid)
        today = datetime.now().date()
        start = today.fromordinal(today.toordinal() - 6).strftime("%Y-%m-%d")
        rows = []
        total = 0
        fart_totals = {}
        for uid, user in group.get("users", {}).items():
            count = sum(int(v) for day, v in user.get("daily_hits", {}).items() if day >= start)
            total += count
            if count:
                rows.append((count, user))
            for fart, amount in user.get("fart_types", {}).items():
                fart_totals[fart] = fart_totals.get(fart, 0) + int(amount)
        rows.sort(key=lambda x: x[0], reverse=True)
        lines = ["📰【本周屁界新闻】", "", f"📅 统计周期：{start} 至 {today.strftime('%Y-%m-%d')}", f"💨 本周中屁总数：{total} 次", ""]
        if rows:
            lines.append("🏆 本周倒霉蛋 TOP 3：")
            for i, (count, user) in enumerate(rows[:3], 1):
                lines.append(f"{['🥇','🥈','🥉'][i-1]} {self._display_name(user)}：{count} 次")
        else:
            lines.append("本周空气质量优秀，暂时没有群友中屁。")
        if fart_totals:
            rare = max(fart_totals.items(), key=lambda x: x[1])
            lines.extend(["", f"📈 历史最常见屁种：{rare[0]}（{rare[1]} 次）"])
        lines.extend(["", "下周屁界风云，敬请期待。"])
        return self._pretty_lines(lines)

    @filter.command("鉴定屁")
    async def identify_fart(self, event: AstrMessageEvent):
        arg = self._command_arg(event, "鉴定屁")
        selected = next((item for item in self.FARTS if item[0] in arg), None)
        if selected is None:
            selected = random.choice(self.FARTS)
        name, effect, emoji = selected
        rarity = "传说级" if name == "全宇宙最响最臭的超级无敌螺旋屁" else random.choice(["普通级", "稀有级", "史诗级"])
        await self._send_formatted(event, self._pretty_lines([
            "🔬【屁种鉴定报告】", "", f"鉴定对象：{emoji}{name}",
            f"危险等级：{rarity}", f"效果描述：{effect}",
            f"鉴定编号：FB-{random.randint(1000, 9999)}", "检测结论：建议保持安全距离。",
        ]))

    @filter.command("月度屁榜")
    async def monthly_leaderboard(self, event: AstrMessageEvent):
        gid = self._gid(event)
        if not gid:
            yield self._result(event, "月度屁榜只能在群里查看。")
            return
        month = datetime.now().strftime("%Y-%m")
        await self._send_formatted(event, self._monthly_news(gid, month, award=False))

    def _monthly_news(self, gid, month, award=False):
        group = self._group(gid)
        rows = []
        total = 0
        for uid, user in group.get("users", {}).items():
            count = sum(int(v) for day, v in user.get("daily_hits", {}).items() if day.startswith(month))
            total += count
            if count:
                rows.append((uid, user, count))
        rows.sort(key=lambda item: item[2], reverse=True)
        lines = ["🏆【月度屁界排行榜】", "", f"📅 统计月份：{month}", f"💨 本月中屁总数：{total} 次", ""]
        if not rows:
            lines.append("本月无人中屁，屁界暂时风平浪静。")
        else:
            lines.append("📊 月度中屁 TOP 10：")
            for index, (uid, user, count) in enumerate(rows[:10], 1):
                medal = ["🥇", "🥈", "🥉"][index - 1] if index <= 3 else f"{index}."
                lines.append(f"{medal} {self._display_name(user)}：{count} 次")
            if award:
                top = rows[0][2]
                winners = [item for item in rows if item[2] == top]
                for _, user, _ in winners:
                    self._award_title(user, "月度屁王")
                lines.extend(["", f"👑 本月屁王：{'、'.join(self._display_name(item[1]) for item in winners)}", "🎖️ 已授予「月度屁王」称号！"])
        return self._pretty_lines(lines)

    def _quiet_window(self):
        """返回免打扰时段的开始、结束分钟；配置无效时返回 None。"""
        try:
            start = str(self.config.get("quiet_start", "00:00"))
            end = str(self.config.get("quiet_end", "08:00"))
            a, b = start.split(":"), end.split(":")
            start_min = int(a[0]) * 60 + int(a[1])
            end_min = int(b[0]) * 60 + int(b[1])
            if not (0 <= start_min < 1440 and 0 <= end_min < 1440):
                return None
            return start_min, end_min
        except (TypeError, ValueError, IndexError):
            return None

    def _quiet(self, now):
        if not self._bool("enable_quiet_hours", True):
            return False
        window = self._quiet_window()
        if not window:
            return False
        start_min, end_min = window
        current = now.hour * 60 + now.minute
        if start_min == end_min:
            return False
        return start_min <= current < end_min if start_min < end_min else current >= start_min or current < end_min

    def _quiet_end_datetime(self, now):
        """计算当前免打扰时段结束的本地时间。"""
        window = self._quiet_window()
        if not window:
            return now
        start_min, end_min = window
        if start_min == end_min:
            return now
        current = now.hour * 60 + now.minute
        end_day = now.date()
        if start_min > end_min and current >= start_min:
            end_day += timedelta(days=1)
        return datetime.combine(end_day, datetime.min.time()).replace(
            hour=end_min // 60, minute=end_min % 60, second=0, microsecond=0
        )

    def _bool(self, key, default):
        value = self.config.get(key, default)
        if isinstance(value, bool):
            return value
        if isinstance(value, str):
            return value.strip().lower() not in ("false", "0", "off", "no", "")
        return bool(value)

    async def _hourly_broadcast(self, gid):
        if not self._bool("enable_hourly_broadcast", True):
            return
        group = self._group(gid)
        if not group.get("hourly_broadcast_enabled", True):
            return
        picked = await self._pick_member(gid)
        if not picked:
            logger.warning("群 %s 无可用群成员，跳过整点放屁播报", gid)
            return
        uid, name = picked
        message = await self._fart_at(gid, uid, name, automatic=True)
        await self._send_group(gid, message)

    async def _trigger_random_event(self, gid):
        """随机分钟独立抽选群事件；所有成员均以昵称显示，不发送 @。"""
        group = self._group(gid)
        # 由调度器按群的 next_random_event_at 到期调用；这里不再进行概率抽签。
        if not self._bool("enable_random_events", True):
            return
        event_pool = [
            "fart_god", "meteor", "alien", "immunity", "explosion", "experiment",
            "rain", "group_stink", "coin_airdrop", "mask_airdrop", "stink_bomb",
        ]
        event_pool.extend(f"bonus_{i:02d}" for i in range(1, len(self.BONUS_EVENTS) + 1))
        selected_event = random.choice(event_pool)

        if selected_event == "fart_god":
            picked = await self._pick_member(gid)
            if not picked:
                logger.warning("群 %s 随机事件 %s 无可用成员，改为发送群级事件播报", gid, selected_event)
                await self._send_group(gid, self._pretty_lines([
                    "🎲【随机事件】", "", "本群触发了一次随机事件，但暂时无法读取可用群成员名单。",
                    "本轮不指定个人目标，事件播报仍正常发送。",
                ]))
                return
            uid, name = picked
            user = self._user(gid, uid, name)
            self._award_title(user, "宇宙臭气始祖")
            lines = [
                "🪐💥【屁神降临·宇宙级紧急警报】", "",
                "检测到未知生命体正在释放超规格臭气！",
                "银河系臭气指数突破极限！",
                f"本次事件的罪魁祸首：{self._display_name(user)}",
                "🏅 解锁称号：宇宙臭气始祖！",
                "时空管理局已建议全员撤离。",
            ]
        elif selected_event == "meteor":
            picked = await self._pick_member(gid)
            if not picked:
                logger.warning("群 %s 随机事件 %s 无可用成员，改为发送群级事件播报", gid, selected_event)
                await self._send_group(gid, self._pretty_lines([
                    "🎲【随机事件】", "", "本群触发了一次随机事件，但暂时无法读取可用群成员名单。",
                    "本轮不指定个人目标，事件播报仍正常发送。",
                ]))
                return
            uid, name = picked
            user = self._user(gid, uid, name)
            self._award_title(user, "天降屁灾幸存者")
            lines = [
                "☄️【天降屁灾】", "",
                "一颗巨型臭气陨石突然划破天际！",
                f"本次受灾（幸存）者：{self._display_name(user)}",
                "现场空气净化器集体宣布提前退休。",
                "🏅 解锁称号：天降屁灾幸存者",
            ]
        elif selected_event == "alien":
            picked = await self._pick_member(gid)
            if not picked:
                logger.warning("群 %s 随机事件 %s 无可用成员，改为发送群级事件播报", gid, selected_event)
                await self._send_group(gid, self._pretty_lines([
                    "🎲【随机事件】", "", "本群触发了一次随机事件，但暂时无法读取可用群成员名单。",
                    "本轮不指定个人目标，事件播报仍正常发送。",
                ]))
                return
            uid, name = picked
            user = self._user(gid, uid, name)
            self._award_title(user, "外星屁文明目击者")
            lines = [
                "👽【外星屁文明入侵】", "",
                "未知飞船向本群投放了外星臭气样本！",
                f"第一目击者：{self._display_name(user)}",
                "外星文明留言：你们的空气质量令人担忧。",
                "🏅 解锁称号：外星屁文明目击者",
            ]
        elif selected_event == "immunity":
            picked = await self._pick_member(gid)
            if not picked:
                logger.warning("群 %s 随机事件 %s 无可用成员，改为发送群级事件播报", gid, selected_event)
                await self._send_group(gid, self._pretty_lines([
                    "🎲【随机事件】", "", "本群触发了一次随机事件，但暂时无法读取可用群成员名单。",
                    "本轮不指定个人目标，事件播报仍正常发送。",
                ]))
                return
            uid, name = picked
            user = self._user(gid, uid, name)
            self._grant_immunity(user, 1)
            lines = [
                "🛡️【臭气免疫者事件】", "",
                "防臭研究所向群内投放了一套紧急防护面罩！",
                f"获得者：{self._display_name(user)}",
                f"免疫次数：+1（有效期 7 天，当前 {self._immunity_count(user)} 次）",
                "下一次屁攻击将自动抵挡。",
            ]
        elif selected_event == "explosion":
            picked_ids, hit_results = [], []
            target_count = random.randint(3, 5)
            for _ in range(target_count):
                picked = await self._pick_member(gid, exclude_id=picked_ids)
                if not picked:
                    break
                uid, name = picked
                picked_ids.append(uid)
                hit_result = await self._fart_at(gid, uid, name, actor_name="屁界大爆炸", automatic=False)
                hit_results.append(self._event_hit_detail(self._user(gid, uid, name), hit_result))
                self._award_title(self._user(gid, uid, name), "屁界爆破专家")
            if not hit_results:
                logger.warning("群 %s 随机事件 %s 未能选出任何成员，改为发送群级事件播报", gid, selected_event)
                await self._send_group(gid, self._pretty_lines([
                    "🎲【随机事件】", "", "本群触发了一次群体随机事件，但暂时无法读取可用群成员名单。",
                    "本轮没有个人中招记录，事件播报仍正常发送。",
                ]))
                return
            affected = [self._display_name(self._user(gid, uid)) for uid in picked_ids]
            lines = ["💥【屁界大爆炸】", "群内臭气反应堆发生连锁爆炸！", "👥 中招详情：" + "；".join(hit_results), "爆炸已暂时平息，请检查防臭面罩。"]
        elif selected_event == "experiment":
            picked = await self._pick_member(gid)
            if not picked:
                logger.warning("群 %s 随机事件 %s 无可用成员，改为发送群级事件播报", gid, selected_event)
                await self._send_group(gid, self._pretty_lines([
                    "🎲【随机事件】", "", "本群触发了一次随机事件，但暂时无法读取可用群成员名单。",
                    "本轮不指定个人目标，事件播报仍正常发送。",
                ]))
                return
            uid, name = picked
            user = self._user(gid, uid, name)
            self._award_title(user, "实验事故幸存者")
            experiment = random.choice(["臭气浓缩液", "反重力屁素", "量子气味催化剂"])
            outcome = random.choice(["免疫次数 +2", "屁币 +40", "触发一次额外放屁"])
            if outcome == "免疫次数 +2":
                self._grant_immunity(user, 2)
            elif outcome == "屁币 +40":
                user["coins"] = int(user.get("coins", 0)) + 40
            else:
                extra = await self._fart_at(gid, uid, name, actor_name="实验事故", automatic=False)
            lines = [
                "🧪【神秘实验事故】", "",
                f"实验室发生了「{experiment}」泄漏！",
                f"事故中心：{self._display_name(user)}",
                f"实验结果：{outcome}",
                "🏅 解锁称号：实验事故幸存者",
            ]
            if outcome == "触发一次额外放屁":
                lines.extend(["", str(extra).strip("\u200b")])
        elif selected_event == "rain":
            picked_ids, hit_results = [], []
            target_count = random.randint(4, 7)
            for _ in range(target_count):
                picked = await self._pick_member(gid, exclude_id=picked_ids)
                if not picked:
                    break
                uid, name = picked
                picked_ids.append(uid)
                hit_result = await self._fart_at(gid, uid, name, actor_name="天降屁雨", automatic=False)
                hit_results.append(self._event_hit_detail(self._user(gid, uid, name), hit_result))
            if not hit_results:
                logger.warning("群 %s 随机事件 %s 未能选出任何成员，改为发送群级事件播报", gid, selected_event)
                await self._send_group(gid, self._pretty_lines([
                    "🎲【随机事件】", "", "本群触发了一次群体随机事件，但暂时无法读取可用群成员名单。",
                    "本轮没有个人中招记录，事件播报仍正常发送。",
                ]))
                return
            affected = [self._display_name(self._user(gid, uid)) for uid in picked_ids]
            lines = ["🌧️💨【天降屁雨】", "气象台预警：本群上空出现大范围屁云！", "👥 中招详情：" + "；".join(hit_results), "请及时晾晒防臭面罩，短时间内不要开窗。"]
        elif selected_event == "group_stink":
            picked_ids, hit_results = [], []
            target_count = random.randint(3, 5)
            for _ in range(target_count):
                picked = await self._pick_member(gid, exclude_id=picked_ids)
                if not picked:
                    break
                uid, name = picked
                picked_ids.append(uid)
                hit_result = await self._fart_at(gid, uid, name, actor_name="全群屁味扩散", automatic=False)
                hit_results.append(self._event_hit_detail(self._user(gid, uid, name), hit_result))
            if not hit_results:
                logger.warning("群 %s 随机事件 %s 未能选出任何成员，改为发送群级事件播报", gid, selected_event)
                await self._send_group(gid, self._pretty_lines([
                    "🎲【随机事件】", "", "本群触发了一次群体随机事件，但暂时无法读取可用群成员名单。",
                    "本轮没有个人中招记录，事件播报仍正常发送。",
                ]))
                return
            affected = [self._display_name(self._user(gid, uid)) for uid in picked_ids]
            lines = ["☣️【全群屁味】", "警报！不明臭气在群聊空间内迅速扩散！", "👥 中招详情：" + "；".join(hit_results), "全群进入临时臭气污染状态，建议集体撤离三秒钟。"]
        elif selected_event == "coin_airdrop":
            picked_ids, rewards = [], []
            target_count = random.randint(2, 4)
            for _ in range(target_count):
                picked = await self._pick_member(gid, exclude_id=picked_ids)
                if not picked:
                    break
                uid, name = picked
                picked_ids.append(uid)
                user = self._user(gid, uid, name)
                amount = random.randint(20, 60)
                user["coins"] = int(user.get("coins", 0)) + amount
                rewards.append(f"{self._display_name(user)}：+{amount} 屁币")
            if not rewards:
                logger.warning("群 %s 随机事件 %s 无可用成员领取奖励，改为发送群级事件播报", gid, selected_event)
                await self._send_group(gid, self._pretty_lines([
                    "🎲【随机事件】", "", "本群触发了一次奖励空投，但暂时无法读取可用群成员名单。",
                    "本轮奖励未发放，事件播报仍正常发送。",
                ]))
                return
            lines = ["🪙【屁币空投】", "屁币运输机误把本群当成了财富回收站！", f"👥 获得奖励：{'；'.join(rewards)}", "请勿询问屁币是否经过消毒。"]
        elif selected_event == "mask_airdrop":
            picked_ids, rewards = [], []
            target_count = random.randint(2, 4)
            for _ in range(target_count):
                picked = await self._pick_member(gid, exclude_id=picked_ids)
                if not picked:
                    break
                uid, name = picked
                picked_ids.append(uid)
                user = self._user(gid, uid, name)
                self._grant_immunity(user, 1)
                rewards.append(f"{self._display_name(user)}：防臭免疫 +1（有效期 7 天，当前 {self._immunity_count(user)} 次）")
            if not rewards:
                logger.warning("群 %s 随机事件 %s 无可用成员领取奖励，改为发送群级事件播报", gid, selected_event)
                await self._send_group(gid, self._pretty_lines([
                    "🎲【随机事件】", "", "本群触发了一次奖励空投，但暂时无法读取可用群成员名单。",
                    "本轮奖励未发放，事件播报仍正常发送。",
                ]))
                return
            lines = ["😷【防臭面罩空投】", "防臭研究所紧急空投了一批面罩！", f"👥 获得免疫：{'；'.join(rewards)}", "请妥善保管，别拿去当眼罩。"]
        elif selected_event == "stink_bomb":
            picked = await self._pick_member(gid)
            if not picked:
                logger.warning("群 %s 随机事件 %s 无可用成员，改为发送群级事件播报", gid, selected_event)
                await self._send_group(gid, self._pretty_lines([
                    "🎲【随机事件】", "", "本群触发了一次随机事件，但暂时无法读取可用群成员名单。",
                    "本轮不指定个人目标，事件播报仍正常发送。",
                ]))
                return
            uid, name = picked
            carrier = self._user(gid, uid, name)
            lines = [
                "💣☣️【臭屁炸弹事件】", "",
                f"{self._display_name(carrier)} 不小心捡到了一枚正在滴滴作响的臭屁炸弹！",
                "倒计时：3……2……1……", "",
                "💥 炸弹爆炸！臭气冲击波向周围扩散！",
            ]
            hit_ids, hit_results = [uid], []
            hit_result = await self._fart_at(gid, uid, name, actor_name="臭屁炸弹", automatic=False)
            hit_results.append(self._event_hit_detail(carrier, hit_result))
            for _ in range(random.randint(2, 4)):
                target = await self._pick_member(gid, exclude_id=hit_ids)
                if not target:
                    break
                target_uid, target_name = target
                hit_ids.append(target_uid)
                hit_result = await self._fart_at(gid, target_uid, target_name, actor_name="臭屁炸弹冲击波", automatic=False)
                hit_results.append(self._event_hit_detail(self._user(gid, target_uid, target_name), hit_result))
            affected = [self._display_name(self._user(gid, target_id)) for target_id in hit_ids]
            lines.extend(["👥 中招详情：" + "；".join(hit_results), "防爆小组提醒：请勿捡拾来历不明的可疑物品。"] )
        elif selected_event.startswith("bonus_"):
            bonus_excluded_ids = []
            index = int(selected_event.split("_")[1]) - 1
            title, description, mode = self.BONUS_EVENTS[index]
            lines = [f"🎲【随机事件：{title}】", "", description]
            if mode in ("multi", "mix"):
                picked_ids, results = [], []
                count = random.randint(2, 5) if mode == "multi" else random.randint(1, 3)
                for _ in range(count):
                    picked = await self._pick_member(gid, exclude_id=picked_ids)
                    if not picked:
                        break
                    uid, name = picked
                    picked_ids.append(uid)
                    hit_result = await self._fart_at(gid, uid, name, actor_name=title, automatic=False)
                    results.append(self._event_hit_detail(self._user(gid, uid, name), hit_result))
                if results:
                    affected = [self._display_name(self._user(gid, uid)) for uid in picked_ids]
                    lines.append("👥 中招详情：" + "；".join(results))
                else:
                    lines.append("👥 中招详情：暂时无法读取群成员名单，本轮未指定个人目标")
                if mode == "mix":
                    lines.append("🎁 混合事件：另有屁币补给！")
                    reward_names = []
                    for _ in range(random.randint(1, 2)):
                        picked = await self._pick_member(gid)
                        if not picked:
                            break
                        uid, name = picked
                        user = self._user(gid, uid, name)
                        amount = random.randint(10, 45)
                        user["coins"] = int(user.get("coins", 0)) + amount
                        reward_names.append(f"{self._display_name(user)}：+{amount} 屁币")
                    if reward_names:
                        lines.append(f"👥 获得奖励：{'、'.join(reward_names)}")
            elif mode == "hit":
                picked = await self._pick_member(gid)
                if picked:
                    uid, name = picked
                    hit_result = await self._fart_at(gid, uid, name, actor_name=title, automatic=False)
                    lines.append("👥 中招详情：" + self._event_hit_detail(self._user(gid, uid, name), hit_result))
                else:
                    lines.append("👥 中招详情：本轮无法读取群成员名单，未指定个人目标")
            elif mode == "coin":
                picked_ids, rewards = [], []
                for _ in range(random.randint(2, 4)):
                    picked = await self._pick_member(gid, exclude_id=picked_ids)
                    if not picked:
                        break
                    uid, name = picked
                    picked_ids.append(uid)
                    bonus_excluded_ids.append(uid)
                    user = self._user(gid, uid, name)
                    amount = random.randint(15, 55)
                    user["coins"] = int(user.get("coins", 0)) + amount
                    rewards.append(f"{self._display_name(user)}：+{amount} 屁币")
                lines.append(f"👥 获得奖励：{'；'.join(rewards)}" if rewards else "👥 获得奖励：暂时无法读取群成员名单，本轮未发放")
            elif mode == "immunity":
                picked_ids, rewards = [], []
                for _ in range(random.randint(1, 3)):
                    picked = await self._pick_member(gid, exclude_id=picked_ids)
                    if not picked:
                        break
                    uid, name = picked
                    picked_ids.append(uid)
                    bonus_excluded_ids.append(uid)
                    user = self._user(gid, uid, name)
                    total = self._grant_immunity(user, 1)
                    rewards.append(f"{self._display_name(user)}：限时免疫 +1（7 天有效，当前 {total} 次）")
                lines.append(f"👥 获得免疫：{'；'.join(rewards)}" if rewards else "👥 获得免疫：暂时无法读取群成员名单，本轮未发放")
            lines.extend(["", "事件已结算，成功产生的奖励与中屁记录已计入个人数据。"])
        else:
            return

        # 多人攻击事件已经直接产生中屁记录；奖励类/剧情类事件额外随机命中一人。
        if selected_event not in ("explosion", "rain", "group_stink") and not (selected_event.startswith("bonus_") and self.BONUS_EVENTS[int(selected_event.split("_")[1]) - 1][2] in ("multi", "mix", "hit")):
            event_hit = await self._pick_member(gid, exclude_id=bonus_excluded_ids if selected_event.startswith("bonus_") else None)
            if event_hit:
                hit_uid, hit_name = event_hit
                extra_result = await self._fart_at(gid, hit_uid, hit_name, actor_name="随机事件", automatic=False)
                lines.extend(["🎯【事件附赠随机放屁】", "🎯 中招详情：" + self._event_hit_detail(self._user(gid, hit_uid, hit_name), extra_result)])

        self._save()
        await self._send_group(gid, self._pretty_lines(self._compact_event_lines(lines)))
        logger.info("群 %s 随机事件已发送：%s", gid, selected_event)

    async def _daily_immunity_broadcast(self, gid, today):
        """每日 00:10 为本群抽选一名免疫者，并发放一次免疫次数。"""
        if not self._bool("enable_daily_immunity", True):
            return
        group = self._group(gid)
        if group.get("daily_immunity_date") == today:
            return
        picked = await self._pick_member(gid)
        if not picked:
            logger.warning("群 %s 暂无可用真实成员，跳过今日免疫者抽选", gid)
            return
        uid, name = picked
        user = self._user(gid, uid, name)
        self._grant_immunity(user, 1)
        group["daily_immunity_date"] = today
        group["daily_immunity_user_id"] = str(uid)
        group["daily_immunity_user_name"] = str(name)
        self._save()
        await self._send_group(gid, self._pretty_lines([
            "🛡️【今日免疫者公布】", "",
            f"📅 日期：{today}",
            f"🏅 今日免疫者：{self._display_name(user)}",
            "防臭面罩已发放：免疫次数 +1",
            f"当前免疫次数：{self._immunity_count(user)} 次（本次发放有效期 7 天）",
            "今日首次遭遇屁攻击时，将自动抵挡一次；本次免疫有效期为 7 天。",
        ]))

    async def _daily_award_broadcast(self, gid, today):
        if not self._bool("enable_daily_award", True):
            return
        group = self._group(gid)
        if group.get("last_daily_award") == today:
            return

        ranked = []
        for uid, user in group.get("users", {}).items():
            count = int(user.get("daily_hits", {}).get(today, 0))
            if count > 0:
                ranked.append((uid, user, count))
        ranked.sort(key=lambda item: item[2], reverse=True)

        if not ranked:
            message = self._pretty_lines([
                "🏆【今日屁王颁奖典礼】",
                "",
                f"📅 日期：{today}",
                "今日无人中屁，屁王宝座暂时空缺！",
                "",
                "明天继续争夺屁界至尊。",
            ])
            await self._send_group(gid, message)
        else:
            top_count = ranked[0][2]
            winners = [item for item in ranked if item[2] == top_count]
            winner_ids = [item[0] for item in winners]
            for winner_id, winner_user, _ in winners:
                self._award_title(winner_user, "今日屁王")
            winner_names = [self._display_name(item[1]) for item in winners]
            lines = [
                "🏆【今日屁王颁奖典礼】",
                "",
                f"📅 日期：{today}",
                f"👑 今日屁王：{'、'.join(winner_names)}",
                f"💨 今日中屁：{top_count} 次",
                "",
                "🥇 今日屁王，实至名归！",
            ]
            if len(ranked) > 1:
                lines.extend(["", "📊 今日中屁 TOP 5："])
                for index, (uid, user, count) in enumerate(ranked[:5], 1):
                    name = str(user.get("name") or f"群友{uid[-4:]}")
                    medal = ["🥇", "🥈", "🥉"][index - 1] if index <= 3 else f"{index}."
                    lines.append(f"{medal} {name}：{count} 次")
            message = self._pretty_lines(lines)
            # 颁奖只展示昵称，绝不 @ 获奖成员，避免触发 QQ 特别提醒。
            await self._send_group(gid, message)

        group["last_daily_award"] = today
        self._save()

    async def _discover_all_groups(self):
        """从 AstrBot v4.0+ 的平台管理器枚举全部已连接平台，再获取每个平台的群列表。"""
        discovered = set()
        known_gids = set(self._umos)
        manager = getattr(self.context, "platform_manager", None)
        platforms = getattr(manager, "platform_insts", None) if manager is not None else None
        if platforms is None and manager is not None:
            getter = getattr(manager, "get_insts", None)
            if callable(getter):
                platforms = getter()
        if platforms is None:
            logger.warning("无法从 AstrBot Context 获取 platform_manager.platform_insts；暂时保留已知群")
            return discovered

        for platform in list(platforms):
            try:
                meta = platform.meta()
                platform_id = str(getattr(meta, "id", "") or "").strip()
                if not platform_id:
                    logger.warning("发现平台实例但缺少 meta.id，跳过群列表发现：%r", platform)
                    continue
                client_getter = getattr(platform, "get_client", None)
                bot = client_getter() if callable(client_getter) else None
                if bot is None:
                    logger.warning("平台 %s 未提供可用 get_client()，无法查询群列表", platform_id)
                    continue
                prefix = f"{platform_id}:GroupMessage"
                self._bot_sources[id(bot)] = {"bot": bot, "prefix": prefix}
                for attr in ("self_id", "bot_id", "uin", "account_id"):
                    self._remember_bot_id(getattr(bot, attr, None))
                api = getattr(bot, "api", None)
                callers = [getattr(api, "call_action", None), getattr(bot, "call_action", None)]
                groups = None
                for caller in callers:
                    if not callable(caller):
                        continue
                    try:
                        result = caller("get_group_list")
                        if hasattr(result, "__await__"):
                            result = await asyncio.wait_for(result, timeout=12)
                        if isinstance(result, dict):
                            result = result.get("data", result.get("groups", result.get("result")))
                        if isinstance(result, (list, tuple)):
                            groups = result
                            break
                    except Exception as exc:
                        logger.warning("平台 %s 获取群列表失败：%s", platform_id, exc)
                if groups is None:
                    logger.warning("平台 %s 未返回群列表；不会将未验证的群标记为已发现", platform_id)
                    continue
                logger.info("放屁大作战平台 %s 已连接，获取到 %s 个群", platform_id, len(groups))
                for item in groups:
                    if isinstance(item, dict):
                        raw_gid = item.get("group_id", item.get("id"))
                    else:
                        raw_gid = getattr(item, "group_id", getattr(item, "id", None))
                    if raw_gid is None:
                        continue
                    gid = str(raw_gid)
                    umo = f"{prefix}:{gid}"
                    self._bots[gid] = bot
                    self._umos[gid] = umo
                    group = self._group(gid)
                    if group.get("session_umo") != umo:
                        group["session_umo"] = umo
                    discovered.add(gid)
            except Exception as exc:
                logger.exception("枚举 AstrBot 平台实例时发生异常：%s", exc)

        if discovered:
            self._save()
            new_gids = discovered - known_gids
            if new_gids:
                logger.info("放屁大作战首次发现并登记 %s 个群", len(new_gids))
        logger.info("放屁大作战群发现完成：平台 %s 个，发现群 %s 个，已知群 %s 个",
                    len(list(platforms)), len(discovered), len(set(self.state.get("groups", {})) | set(self._umos)))
        return discovered

    async def _announcement_loop(self):
        while True:
            now = datetime.now()
            slot = now.strftime("%Y-%m-%d-%H")
            try:
                hourly_minute = int(self.config.get("hourly_broadcast_minute", 0))
            except (TypeError, ValueError):
                hourly_minute = 0
            hourly_minute = max(0, min(59, hourly_minute))
            if now.minute == hourly_minute and self._last_hour_slot != slot:
                self._last_hour_slot = slot
                if self._quiet(now):
                    logger.info("免打扰时段，跳过本轮定时放屁与随机事件")
                else:
                    await self._discover_all_groups()
                    all_gids = set(self.state.get("groups", {}).keys()) | set(self._umos.keys())
                    for gid in sorted(all_gids):
                        try:
                            # 群主关闭的仅是每小时随机放屁。
                            await self._hourly_broadcast(gid)
                        except Exception as exc:
                            logger.warning("群 %s 整点定时任务失败：%s", gid, exc)
            # 定期刷新机器人完整群列表，避免新群未发言过就不进入事件调度范围。
            discovery_slot = now.strftime("%Y-%m-%d-%H-") + str(now.minute // 5)
            if self._last_event_discovery_slot != discovery_slot:
                self._last_event_discovery_slot = discovery_slot
                try:
                    await self._discover_all_groups()
                except Exception as exc:
                    logger.warning("随机事件定期刷新群列表失败，继续使用已知群：%s", exc)
            if self._bool("enable_random_events", True):
                all_event_gids = set(self.state.get("groups", {}).keys()) | set(self._umos.keys())
                for gid in sorted(all_event_gids):
                    try:
                        group = self._group(gid)
                        due_at = group.get("next_random_event_at")
                        # 随机事件与整点播报共用免打扰时段；到期事件顺延至免打扰结束。
                        if self._quiet(now):
                            quiet_end = self._quiet_end_datetime(now).timestamp()
                            if not isinstance(due_at, (int, float)) or due_at <= now.timestamp():
                                group["next_random_event_at"] = quiet_end
                                self._save()
                            continue
                        if not isinstance(due_at, (int, float)):
                            # 首次启用时错开 3–10 分钟，避免所有群同时刷事件。
                            due_at = now.timestamp() + random.randint(180, 600)
                            group["next_random_event_at"] = due_at
                            self._save()
                            continue
                        if now.timestamp() < due_at:
                            continue
                        # 每次倒计时到期后安排下一轮；概率为 0 时可完全暂停事件但保留调度。
                        next_delay = random.randint(15 * 60, 25 * 60)
                        group["next_random_event_at"] = now.timestamp() + next_delay
                        self._save()
                        try:
                            probability = int(self.config.get("random_event_probability", 100))
                        except (TypeError, ValueError):
                            probability = 100
                        probability = max(0, min(100, probability))
                        if random.randint(1, 100) > probability:
                            logger.info("群 %s 随机事件本轮未通过概率抽选（概率 %s%%），下一轮约 %s 分钟后", gid, probability, round(next_delay / 60))
                            continue
                        logger.info("群 %s 随机事件到期并通过概率抽选（概率 %s%%），下一次预计 %s 分钟后", gid, probability, round(next_delay / 60))
                        await asyncio.wait_for(self._trigger_random_event(gid), timeout=45)
                    except Exception as exc:
                        # 发送失败时短间隔重试，避免一次异常让本群长时间没有事件。
                        group = self._group(gid)
                        group["next_random_event_at"] = datetime.now().timestamp() + 120
                        self._save()
                        logger.exception("群 %s 随机事件触发/发送失败，2 分钟后重试：%s", gid, exc)
            if now.hour == 23 and now.minute == 10 and now.weekday() == 6 and self._bool("enable_weekly_news", True):
                week_key = now.strftime("%Y-%m-%d")
                await self._discover_all_groups()
                all_gids = set(self.state.get("groups", {}).keys()) | set(self._umos.keys())
                for gid in sorted(all_gids):
                    try:
                        group = self._group(gid)
                        if group.get("weekly_news_date") != week_key:
                            await self._send_group(gid, self._weekly_news(gid))
                            group["weekly_news_date"] = week_key
                            self._save()
                    except Exception as exc:
                        logger.warning("群 %s 每周屁界新闻播报失败：%s", gid, exc)
            if now.day == 1 and now.hour == 23 and now.minute == 20 and self._bool("enable_monthly_news", True):
                month_key = now.strftime("%Y-%m-%d")
                previous_month = (now.date().replace(day=1) - timedelta(days=1)).strftime("%Y-%m")
                await self._discover_all_groups()
                all_gids = set(self.state.get("groups", {}).keys()) | set(self._umos.keys())
                for gid in sorted(all_gids):
                    try:
                        group = self._group(gid)
                        if group.get("monthly_news_date") != month_key:
                            await self._send_group(gid, self._monthly_news(gid, previous_month, award=True))
                            group["monthly_news_date"] = month_key
                            self._save()
                    except Exception as exc:
                        logger.warning("群 %s 月度屁界排行榜播报失败：%s", gid, exc)
            if now.hour == 0 and now.minute >= 10:
                today = now.strftime("%Y-%m-%d")
                await self._discover_all_groups()
                all_gids = set(self.state.get("groups", {}).keys()) | set(self._umos.keys())
                for gid in sorted(all_gids):
                    try:
                        await self._daily_immunity_broadcast(gid, today)
                    except Exception as exc:
                        logger.warning("群 %s 今日免疫者公布失败：%s", gid, exc)
            if now.hour == 23 and now.minute == 0:
                today = now.strftime("%Y-%m-%d")
                await self._discover_all_groups()
                all_gids = set(self.state.get("groups", {}).keys()) | set(self._umos.keys())
                for gid in sorted(all_gids):
                    try:
                        await self._daily_award_broadcast(gid, today)
                    except Exception as exc:
                        logger.warning("群 %s 今日屁王颁奖播报失败：%s", gid, exc)
            await asyncio.sleep(max(1, 60 - datetime.now().second))

    async def _announcement_supervisor(self):
        """守护定时循环：任何未捕获异常都不能让随机事件永久停摆。"""
        while True:
            try:
                await self._announcement_loop()
            except asyncio.CancelledError:
                raise
            except Exception as exc:
                logger.exception("放屁大作战调度循环意外退出，5 秒后自动恢复：%s", exc)
                await asyncio.sleep(5)

    async def initialize(self):
        self._scheduler_task = asyncio.create_task(self._announcement_supervisor())
        logger.info("放屁大作战调度守护已启动：随机事件按群独立倒计时触发（15–25 分钟），支持概率配置与免打扰时段，异常退出将自动恢复")

    async def terminate(self):
        if self._scheduler_task and not self._scheduler_task.done():
            self._scheduler_task.cancel()
            try:
                await self._scheduler_task
            except asyncio.CancelledError:
                pass
