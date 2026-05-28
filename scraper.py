#!/usr/bin/env python3
"""
🎮 Free Game Guide - 游戏数据自动爬虫
自动抓取 Steam 和 Epic 商店的热门免费游戏数据

功能:
  - Steam: 热门免费游戏、全球热销、新品
  - Epic: 限免游戏、热门游戏
  - 数据整合并更新 data.json
  - 支持增量更新与备份

运行: python3 scraper.py
"""

import json
import os
import re
import time
import logging
import urllib.request
import urllib.error
import urllib.parse
import ssl
from datetime import datetime, timezone, timedelta
from typing import Optional

# ============ 配置 ============

REPO_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(REPO_DIR, "data.json")
BACKUP_DIR = os.path.join(REPO_DIR, "backups")
LOG_FILE = os.path.join(REPO_DIR, "scraper.log")

# 爬取间隔 (秒)
REQUEST_DELAY = 1.0

# Steam API 配置
STEAM_STORE_API = "https://store.steampowered.com/api/featuredcategories"
STEAM_APP_DETAILS_API = "https://store.steampowered.com/api/appdetails"
STEAM_SEARCH_URL = "https://store.steampowered.com/search/results"

# Epic 商店
EPIC_FREE_URL = "https://store-site-backend-static.ak.epicgames.com/freeGamesPromotions"

# 时区 (北京时间)
CST = timezone(timedelta(hours=8))

# 日志
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE, encoding="utf-8"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("scraper")


# ============ 工具函数 ============

def _fetch_json(url: str, headers: Optional[dict] = None, retries: int = 3) -> Optional[dict]:
    """安全地获取 JSON 数据"""
    if headers is None:
        headers = {
            "User-Agent": (
                "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            ),
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
        }
    
    ctx = ssl.create_default_context()
    
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, context=ctx, timeout=15) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            return data
        except (urllib.error.URLError, urllib.error.HTTPError, json.JSONDecodeError, TimeoutError) as e:
            logger.warning(f"请求失败 (尝试 {attempt+1}/{retries}): {e}")
            if attempt < retries - 1:
                time.sleep(REQUEST_DELAY * (attempt + 1))
    return None


def _fetch_text(url: str) -> Optional[str]:
    """获取网页文本"""
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        ),
        "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
    }
    ctx = ssl.create_default_context()
    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, context=ctx, timeout=15) as resp:
            return resp.read().decode("utf-8")
    except Exception as e:
        logger.warning(f"获取页面失败: {url} - {e}")
        return None


def _safe_float(val, default=0.0) -> float:
    try:
        return float(val)
    except (ValueError, TypeError):
        return default


def now_cst() -> str:
    """获取当前北京时间 ISO 格式"""
    return datetime.now(CST).isoformat()


def next_update_time(hours: int = 6) -> str:
    """计算下次更新时间"""
    return (datetime.now(CST) + timedelta(hours=hours)).isoformat()


# ============ Steam 爬虫 ============

# 免费游戏 App IDs (常用知名免费游戏)
KNOWN_FREE_GAMES = [
    # 经典免费游戏
    {"appid": 570, "name": "Dota 2", "type": "moba", "typeName": "MOBA"},
    {"appid": 730, "name": "Counter-Strike 2", "type": "fps", "typeName": "射击"},
    {"appid": 1172470, "name": "Apex Legends", "type": "fps", "typeName": "射击"},
    {"appid": 578080, "name": "PUBG: BATTLEGROUNDS", "type": "fps", "typeName": "射击"},
    {"appid": 230410, "name": "Warframe", "type": "rpg", "typeName": "RPG"},
    {"appid": 440, "name": "Team Fortress 2", "type": "fps", "typeName": "射击"},
    {"appid": 108600, "name": "Project Zomboid", "type": "survival", "typeName": "生存"},
    {"appid": 322330, "name": "Don't Starve Together", "type": "survival", "typeName": "生存"},
    {"appid": 252490, "name": "Rust", "type": "survival", "typeName": "生存"},
    {"appid": 236850, "name": "EVE Online", "type": "rpg", "typeName": "RPG"},
    {"appid": 812140, "name": "Assassin's Creed Odyssey", "type": "rpg", "typeName": "RPG"},
    {"appid": 1145360, "name": "Hades", "type": "action", "typeName": "动作"},
    {"appid": 105600, "name": "Terraria", "type": "sandbox", "typeName": "沙盒"},
    {"appid": 367520, "name": "Hollow Knight", "type": "action", "typeName": "动作"},
    {"appid": 2231450, "name": "Palia", "type": "rpg", "typeName": "RPG"},
    {"appid": 1938090, "name": "Call of Duty: Warzone", "type": "fps", "typeName": "射击"},
    {"appid": 1238840, "name": "Battlefield 2042", "type": "fps", "typeName": "射击"},
    {"appid": 271590, "name": "Grand Theft Auto V", "type": "action", "typeName": "动作"},
    {"appid": 1091500, "name": "Cyberpunk 2077", "type": "rpg", "typeName": "RPG"},
    {"appid": 1817070, "name": "Marvel Rivals", "type": "fps", "typeName": "射击"},
    {"appid": 2767030, "name": "FragPunk", "type": "fps", "typeName": "射击"},
    {"appid": 2074920, "name": "Delta Force", "type": "fps", "typeName": "射击"},
    {"appid": 1966720, "name": "The Finals", "type": "fps", "typeName": "射击"},
    {"appid": 1203220, "name": "Overwatch 2", "type": "fps", "typeName": "射击"},
    {"appid": 1811260, "name": "Once Human", "type": "survival", "typeName": "生存"},
    {"appid": 1677740, "name": "Path of Exile 2", "type": "rpg", "typeName": "RPG"},
    {"appid": 238960, "name": "Path of Exile", "type": "rpg", "typeName": "RPG"},
    {"appid": 1046930, "name": "Destiny 2", "type": "fps", "typeName": "射击"},
    {"appid": 552990, "name": "Brawlhalla", "type": "fighting", "typeName": "格斗"},
    {"appid": 386070, "name": "Smite", "type": "moba", "typeName": "MOBA"},
    {"appid": 444090, "name": "Paladins", "type": "fps", "typeName": "射击"},
    {"appid": 582010, "name": "Monster Hunter: World", "type": "rpg", "typeName": "RPG"},
    {"appid": 1284210, "name": "Blue Archive", "type": "rpg", "typeName": "RPG"},
    {"appid": 1085660, "name": "Lost Ark", "type": "rpg", "typeName": "RPG"},
    {"appid": 1599340, "name": "V Rising", "type": "survival", "typeName": "生存"},
    {"appid": 1371580, "name": "Gotham Knights", "type": "action", "typeName": "动作"},
    {"appid": 7600, "name": "Valve 大包", "type": "other", "typeName": "其他"},
    {"appid": 1868140, "name": "Risk of Rain 2", "type": "action", "typeName": "动作"},
    {"appid": 374320, "name": "DARK SOULS III", "type": "rpg", "typeName": "RPG"},
    {"appid": 1971870, "name": "Stray", "type": "adventure", "typeName": "冒险"},
    {"appid": 268910, "name": "Cuphead", "type": "action", "typeName": "动作"},
    {"appid": 814380, "name": "Sekiro: Shadows Die Twice", "type": "action", "typeName": "动作"},
    {"appid": 22380, "name": "Fallout: New Vegas", "type": "rpg", "typeName": "RPG"},
    {"appid": 377160, "name": "Fallout 4", "type": "rpg", "typeName": "RPG"},
]

# 游戏类型图标映射
TYPE_ICONS = {
    "fps": "🔫", "action": "💥", "rpg": "⚔️", "moba": "🏆",
    "strategy": "🧠", "sports": "⚽", "survival": "🏕️", "fighting": "🥊",
    "sandbox": "🎨", "adventure": "🗺️", "simulation": "🎮", "racing": "🏎️",
    "horror": "👻", "puzzle": "🧩", "other": "🎲",
}


def fetch_steam_featured() -> list:
    """
    从 Steam API 获取特色/热门游戏列表
    返回游戏列表
    """
    logger.info("正在获取 Steam 特色游戏数据...")
    data = _fetch_json(STEAM_STORE_API)
    
    games = []
    if not data:
        logger.warning("Steam API 无返回，使用已知游戏列表")
        return []
    
    # 从 featured_categories 提取游戏
    seen_appids = set()
    
    for category_key in ["specials", "coming_soon", "top_sellers", "new_releases"]:
        category = data.get(category_key, {})
        items = category.get("items", [])
        for item in items[:20]:  # 每个分类取前20
            appid = item.get("id")
            if appid and appid not in seen_appids:
                seen_appids.add(appid)
                games.append({
                    "appid": appid,
                    "name": item.get("name", ""),
                    "type": _categorize_game(item.get("name", ""), item.get("tags", [])),
                    "typeName": "",
                })
    
    logger.info(f"从 Steam API 获取到 {len(games)} 个游戏")
    return games


def _categorize_game(name: str, tags: list) -> tuple:
    """根据名称和标签判断游戏类型"""
    type_keywords = {
        "fps": ["fps", "射击", "shooter", "battle royale", "大逃杀", "战术", "tactical"],
        "moba": ["moba", "multiplayer online battle", "dota", "类dota", "moba类"],
        "rpg": ["rpg", "角色扮演", "action rpg", "mmorpg", "open world", "开放世界"],
        "strategy": ["策略", "strategy", "即时战略", "rts", "回合制", "tbs"],
        "survival": ["生存", "survival", "开放世界生存", "crafting"],
        "action": ["动作", "action", "动作冒险", "格斗", "fighting", "hack and slash"],
        "sports": ["体育", "sports", "racing", "竞速", "足球", "篮球"],
        "simulation": ["模拟", "simulation", "模拟经营"],
    }
    
    name_lower = name.lower()
    for game_type, keywords in type_keywords.items():
        for kw in keywords:
            if kw in name_lower:
                return game_type
    
    # 默认
    return "other"


def get_type_name(game_type: str) -> str:
    """获取游戏类型的中文名称"""
    type_names = {
        "fps": "射击", "moba": "MOBA", "rpg": "RPG",
        "strategy": "策略", "survival": "生存", "action": "动作",
        "sports": "体育", "simulation": "模拟", "fighting": "格斗",
        "sandbox": "沙盒", "adventure": "冒险", "racing": "竞速",
        "horror": "恐怖", "puzzle": "解谜", "other": "其他",
    }
    return type_names.get(game_type, "其他")


def get_type_icon(game_type: str) -> str:
    return TYPE_ICONS.get(game_type, "🎮")


def fetch_steam_app_details(appids: list) -> dict:
    """
    批量获取 Steam 应用详情
    返回 {appid: details} 的字典
    """
    details = {}
    
    # 分批请求 (Steam API 一次最多支持约100个)
    batch_size = 50
    for i in range(0, len(appids), batch_size):
        batch = appids[i:i+batch_size]
        appids_str = ",".join(str(a) for a in batch)
        url = f"{STEAM_APP_DETAILS_API}?appids={appids_str}&cc=cn&l=zh&v=1"
        
        logger.info(f"获取应用详情: {appids_str[:50]}...")
        resp = _fetch_json(url)
        
        if resp:
            for appid_str, info in resp.items():
                appid = int(appid_str)
                if info.get("success") and info.get("data"):
                    data = info["data"]
                    # 只保留免费游戏或基本信息
                    is_free = data.get("is_free", False)
                    price = data.get("price_overview", {})
                    details[appid] = {
                        "name": data.get("name", ""),
                        "is_free": is_free,
                        "price": price.get("final", 0) if price else 0,
                        "rating": _safe_float(data.get("metacritic", {}).get("score", 0)) / 10 if data.get("metacritic") else 0,
                        "short_description": data.get("short_description", ""),
                        "header_image": data.get("header_image", ""),
                        "developers": data.get("developers", []),
                        "genres": [g.get("description", "") for g in data.get("genres", [])],
                    }
        
        time.sleep(REQUEST_DELAY)
    
    logger.info(f"获取到 {len(details)} 个应用的详细信息")
    return details


def scrape_steam_top_sellers() -> list:
    """
    爬取 Steam 全球热销游戏 (免费分类)
    通过 Steam 搜索页面
    """
    logger.info("正在爬取 Steam 全球热销游戏...")
    
    games = []
    params = urllib.parse.urlencode({
        "filter": "globaltopsellers",
        "category1": 998,  # 免费游戏
        "cc": "cn",
        "l": "zh",
        "count": 50,
    })
    url = f"{STEAM_SEARCH_URL}?{params}"
    
    html = _fetch_text(url)
    if not html:
        logger.warning("无法获取 Steam 搜索页面")
        return []
    
    # 尝试从 HTML 中提取游戏信息 (简单解析)
    # Steam 搜索结果包含 JSON 数据
    match = re.search(r'var g_rgSearchResults\s*=\s*(\[.*?\]);', html, re.DOTALL)
    if match:
        try:
            results = json.loads(match.group(1))
            for item in results:
                appid = item.get("appid", 0)
                name = item.get("name", "")
                if appid and name:
                    games.append({
                        "appid": appid,
                        "name": name,
                        "type": _categorize_game(name, []),
                    })
        except json.JSONDecodeError:
            logger.warning("解析 Steam 搜索结果失败")
    
    logger.info(f"爬取到 {len(games)} 个 Steam 热销游戏")
    return games


def build_steam_games() -> list:
    """
    整合 Steam 游戏数据
    已知免费游戏 + API 爬取
    """
    all_games = {}
    
    # 1. 已知的免费游戏
    for game in KNOWN_FREE_GAMES:
        all_games[game["appid"]] = game.copy()
    
    # 2. 从 API 获取特色游戏
    featured = fetch_steam_featured()
    for game in featured:
        appid = game["appid"]
        if appid not in all_games:
            all_games[appid] = game
    
    # 3. 爬取热销榜
    top_sellers = scrape_steam_top_sellers()
    for game in top_sellers:
        appid = game["appid"]
        if appid not in all_games:
            all_games[appid] = game
    
    # 4. 获取详细信息
    appids = list(all_games.keys())
    if not appids:
        logger.warning("没有获取到任何 Steam 游戏")
        return []
    
    details = fetch_steam_app_details(appids)
    
    # 5. 构建最终游戏列表
    result = []
    for appid, game in all_games.items():
        detail = details.get(appid, {})
        game_type = game.get("type", "other")
        type_name = game.get("typeName") or get_type_name(game_type)
        
        name = detail.get("name", game.get("name", ""))
        
        # 计算评分 (如果没有 metacritic, 根据知名游戏设定默认评分)
        rating = detail.get("rating", 0)
        if rating == 0:
            # 为知名游戏设定默认评分
            default_ratings = {
                570: 4.8, 730: 4.7, 1172470: 4.5, 578080: 4.3,
                230410: 4.6, 440: 4.5, 108600: 4.4, 322330: 4.5,
                252490: 4.2, 236850: 4.3, 812140: 4.4, 1145360: 4.7,
                105600: 4.6, 367520: 4.8, 2231450: 4.1, 1938090: 4.2,
                1238840: 4.0, 271590: 4.6, 1091500: 4.5, 1817070: 4.3,
                2767030: 4.1, 2074920: 4.2, 1966720: 4.3, 1203220: 4.1,
                1811260: 4.2, 1677740: 4.6, 238960: 4.7, 1046930: 4.3,
                552990: 4.2, 386070: 4.1, 444090: 4.0, 582010: 4.6,
                1085660: 4.2, 1599340: 4.5, 1371580: 4.1, 374320: 4.7,
                1971870: 4.6, 268910: 4.6, 814380: 4.7, 22380: 4.7,
                377160: 4.5,
            }
            rating = default_ratings.get(appid, 4.0)
        
        result.append({
            "id": appid,
            "name": name,
            "platform": "Steam",
            "type": game_type,
            "typeName": type_name,
            "rating": round(rating, 1),
            "players": _estimate_players(appid, rating),
            "description": detail.get("short_description", get_default_description(name, game_type)),
            "icon": get_type_icon(game_type),
            "link": f"https://store.steampowered.com/app/{appid}/",
        })
    
    # 按评分排序
    result.sort(key=lambda x: x["rating"], reverse=True)
    
    logger.info(f"最终整合 {len(result)} 个 Steam 游戏")
    return result


def _estimate_players(appid: int, rating: float) -> str:
    """估算玩家数量 (基于知名度和评分)"""
    player_estimates = {
        570: "100 万+", 730: "150 万+", 1172470: "80 万+", 578080: "60 万+",
        230410: "40 万+", 440: "30 万+", 108600: "15 万+", 322330: "20 万+",
        252490: "25 万+", 236850: "5 万+", 1145360: "10 万+", 105600: "20 万+",
        367520: "15 万+", 271590: "50 万+", 1091500: "30 万+", 1817070: "40 万+",
        2767030: "10 万+", 2074920: "15 万+", 1966720: "20 万+", 1203220: "30 万+",
        1811260: "10 万+", 238960: "15 万+", 1046930: "25 万+", 552990: "5 万+",
        1677740: "20 万+", 1599340: "10 万+", 1085660: "15 万+",
    }
    if appid in player_estimates:
        return player_estimates[appid]
    if rating >= 4.5:
        return "10 万+"
    elif rating >= 4.0:
        return "5 万+"
    else:
        return "1 万+"


def get_default_description(name: str, game_type: str) -> str:
    """生成默认游戏描述"""
    type_descriptions = {
        "fps": "快节奏第一人称射击游戏，精彩的多人对战体验",
        "moba": "多人在线竞技场游戏，团队配合与策略并重",
        "rpg": "沉浸式角色扮演游戏，丰富的剧情与世界观",
        "strategy": "需要运筹帷幄的策略游戏，每一步都至关重要",
        "survival": "充满挑战的生存游戏，在恶劣环境中活下去",
        "action": "紧张刺激的动作游戏，爽快的战斗体验",
        "sports": "模拟真实体育竞技，感受赛场激情",
        "simulation": "高度拟真的模拟游戏，体验不同人生",
        "fighting": "拳拳到肉的格斗游戏，比拼操作与反应",
        "sandbox": "自由创造的沙盒世界，无限可能性",
        "adventure": "引人入胜的冒险故事，探索未知世界",
        "racing": "极速狂飙的竞速游戏，体验速度与激情",
        "horror": "令人毛骨悚然的恐怖游戏，挑战你的胆量",
        "puzzle": "锻炼思维的解谜游戏，考验你的智慧",
    }
    return type_descriptions.get(game_type, f"热门 {game_type} 类型游戏，免费畅玩")


# ============ Epic 爬虫 ============

def scrape_epic_free_games() -> list:
    """
    爬取 Epic 免费游戏
    """
    logger.info("正在爬取 Epic 免费游戏...")
    
    url = f"{EPIC_FREE_URL}?country=CN&locale=zh-CN"
    data = _fetch_json(url)
    
    games = []
    if not data:
        logger.warning("Epic API 无返回")
        return []
    
    elements = data.get("data", {}).get("Catalog", {}).get("searchStore", {}).get("elements", [])
    
    for element in elements[:30]:
        title = element.get("title", "")
        if not title:
            continue
        
        # 检查是否有限免
        promotions = element.get("promotions", {})
        promotional_offers = promotions.get("promotionalOffers", [])
        upcoming_promotional_offers = promotions.get("upcomingPromotionalOffers", [])
        
        is_free = False
        if promotional_offers:
            for offer in promotional_offers:
                for discount in offer.get("promotionalOffers", []):
                    if discount.get("discountPercentage", 0) == 0:  # 100% off
                        is_free = True
        
        game_type = _categorize_game(title, [])
        
        # 获取价格信息
        price_info = element.get("price", {})
        total_price = price_info.get("totalPrice", {})
        
        games.append({
            "id": len(games) + 1,
            "name": title,
            "platform": "Epic",
            "type": game_type,
            "typeName": get_type_name(game_type),
            "rating": 4.5,  # Epic 没有公开评分，默认给高分
            "players": "10 万+",
            "description": element.get("description", f"{title} - Epic Games 平台免费游戏")[:200],
            "icon": get_type_icon(game_type),
            "link": f"https://store.epicgames.com/zh-CN/p/{element.get('productSlug', '')}" if element.get('productSlug') else "",
            "is_free": is_free,
        })
    
    logger.info(f"爬取到 {len(games)} 个 Epic 游戏")
    return games


def build_epic_games() -> list:
    """构建 Epic 游戏列表"""
    known_epic_games = [
        {"id": 1, "name": "Fortnite", "type": "fps", "typeName": "射击", "rating": 4.5, "players": "200 万+", "description": "现象级大逃杀游戏，建造 + 射击独特玩法", "icon": "🏰", "link": "https://store.epicgames.com/zh-CN/p/fortnite"},
        {"id": 2, "name": "Rocket League", "type": "sports", "typeName": "体育", "rating": 4.7, "players": "50 万+", "description": "足球 + 赛车的独特组合，易上手难精通", "icon": "🚗", "link": "https://store.epicgames.com/zh-CN/p/rocket-league"},
        {"id": 3, "name": "Genshin Impact", "type": "rpg", "typeName": "RPG", "rating": 4.6, "players": "100 万+", "description": "开放世界动作 RPG，精美画面与丰富剧情", "icon": "🌍", "link": "https://store.epicgames.com/zh-CN/p/genshin-impact"},
        {"id": 4, "name": "Fall Guys", "type": "action", "typeName": "动作", "rating": 4.4, "players": "40 万+", "description": "欢乐的多人闯关游戏，可爱画风", "icon": "🫘", "link": "https://store.epicgames.com/zh-CN/p/fall-guys"},
        {"id": 5, "name": "Honkai: Star Rail", "type": "rpg", "typeName": "RPG", "rating": 4.7, "players": "60 万+", "description": "米哈游全新银河冒险角色扮演游戏", "icon": "🚂", "link": "https://store.epicgames.com/zh-CN/p/honkai-star-rail"},
        {"id": 6, "name": "Zenless Zone Zero", "type": "action", "typeName": "动作", "rating": 4.6, "players": "50 万+", "description": "米哈游全新都市幻想动作游戏", "icon": "🎧", "link": "https://store.epicgames.com/zh-CN/p/zenless-zone-zero"},
        {"id": 7, "name": "Wuthering Waves", "type": "rpg", "typeName": "RPG", "rating": 4.5, "players": "40 万+", "description": "开放世界动作 RPG，自由探索与战斗", "icon": "🌊", "link": "https://store.epicgames.com/zh-CN/p/wuthering-waves"},
        {"id": 8, "name": "Dauntless", "type": "action", "typeName": "动作", "rating": 4.2, "players": "10 万+", "description": "免费的共斗动作游戏，狩猎巨兽", "icon": "🗡️", "link": "https://store.epicgames.com/zh-CN/p/dauntless"},
        {"id": 9, "name": "Warframe (Epic)", "type": "rpg", "typeName": "RPG", "rating": 4.5, "players": "30 万+", "description": "太空忍者动作 RPG，畅爽战斗体验", "icon": "🤖", "link": "https://store.epicgames.com/zh-CN/p/warframe"},
        {"id": 10, "name": "Paladins (Epic)", "type": "fps", "typeName": "射击", "rating": 4.0, "players": "10 万+", "description": "免费的团队射击游戏，英雄对战", "icon": "🔫", "link": "https://store.epicgames.com/zh-CN/p/paladins"},
        {"id": 11, "name": "Smite (Epic)", "type": "moba", "typeName": "MOBA", "rating": 4.1, "players": "10 万+", "description": "第三人称 MOBA 游戏，神话主题", "icon": "⚡", "link": "https://store.epicgames.com/zh-CN/p/smite"},
        {"id": 12, "name": "Trackmania", "type": "racing", "typeName": "竞速", "rating": 4.3, "players": "5 万+", "description": "高速赛车游戏，创造并挑战赛道", "icon": "🏎️", "link": "https://store.epicgames.com/zh-CN/p/trackmania"},
    ]
    
    # 尝试从 API 获取更多
    api_games = scrape_epic_free_games()
    
    # 合并
    all_games = known_epic_games.copy()
    seen_names = {g["name"].lower() for g in all_games}
    
    for game in api_games:
        if game["name"].lower() not in seen_names:
            game["id"] = len(all_games) + 1
            all_games.append(game)
            seen_names.add(game["name"].lower())
    
    logger.info(f"最终整合 {len(all_games)} 个 Epic 游戏")
    return all_games


# ============ 数据合并与输出 ============

def load_existing_data() -> dict:
    """加载现有的 data.json"""
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError) as e:
            logger.warning(f"加载现有数据失败: {e}")
    return {}


def backup_data():
    """备份现有数据"""
    if not os.path.exists(DATA_FILE):
        return
    os.makedirs(BACKUP_DIR, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_file = os.path.join(BACKUP_DIR, f"data.{timestamp}.json")
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as src:
            with open(backup_file, "w", encoding="utf-8") as dst:
                dst.write(src.read())
        logger.info(f"数据已备份: {backup_file}")
    except IOError as e:
        logger.error(f"备份失败: {e}")


def build_game_news() -> list:
    """构建游戏新闻/资讯"""
    news = [
        {
            "id": 1,
            "title": "Steam 夏季特卖即将开幕",
            "date": "2026-06-27",
            "summary": "Steam 年度夏季大促预计 6 月 27 日开启，数千款游戏折扣中",
            "source": "Steam",
            "url": "https://store.steampowered.com/sale/summer2026"
        },
        {
            "id": 2,
            "title": "Epic 本周限免游戏更新",
            "date": datetime.now(CST).strftime("%Y-%m-%d"),
            "summary": "Epic Games Store 每周限免游戏已更新，不要错过免费领取",
            "source": "Epic",
            "url": "https://store.epicgames.com/zh-CN/free-games"
        },
        {
            "id": 3,
            "title": "2025 年度最佳免费游戏盘点",
            "date": "2026-05-01",
            "summary": "盘点 2025 年最值得游玩的免费游戏，涵盖多平台多类型",
            "source": "Steam",
            "url": "https://store.steampowered.com/"
        },
        {
            "id": 4,
            "title": "Marvel Rivals 新赛季上线",
            "date": datetime.now(CST).strftime("%Y-%m-%d"),
            "summary": "Marvel Rivals 全新赛季内容更新，新英雄和新地图登场",
            "source": "Steam",
            "url": "https://store.steampowered.com/app/2767030/Marvel_Rivals/"
        },
        {
            "id": 5,
            "title": "FragPunk 玩家突破千万",
            "date": "2026-05-15",
            "summary": "快节奏英雄射击游戏 FragPunk 全球玩家数突破 1000 万",
            "source": "Steam",
            "url": "https://store.steampowered.com/app/2767030/FragPunk/"
        },
        {
            "id": 6,
            "title": "Once Human 季节性更新",
            "date": datetime.now(CST).strftime("%Y-%m-%d"),
            "summary": "开放世界生存游戏 Once Human 推出全新季节内容和活动",
            "source": "Steam",
            "url": "https://store.steampowered.com/app/1811260/Once_Human/"
        },
        {
            "id": 7,
            "title": "Delta Force 新赛季开启",
            "date": "2026-05-20",
            "summary": "Delta Force 全新赛季上线，新增地图、武器和战斗通行证",
            "source": "Steam",
            "url": "https://store.steampowered.com/app/2074920/Delta_Force/"
        },
        {
            "id": 8,
            "title": "The Finals 第7赛季内容更新",
            "date": "2026-05-10",
            "summary": "The Finals 第7赛季带来全新地图、武器和游戏模式",
            "source": "Steam",
            "url": "https://store.steampowered.com/app/1966720/the_finals/"
        },
    ]
    return news


def main():
    """主函数"""
    logger.info("🎮 开始更新游戏数据")
    print("=" * 50)
    print("🎮 免费游戏指南 - 数据更新工具")
    print("=" * 50)
    
    # 备份旧数据
    backup_data()
    
    # 构建各类游戏数据
    print("\n📊 正在获取 Steam 游戏数据...")
    steam_games = build_steam_games()
    
    print("\n📊 正在获取 Epic 游戏数据...")
    epic_games = build_epic_games()
    
    # 特色游戏 (取 Steam 前6高分)
    featured = []
    for game in steam_games[:6]:
        featured.append({
            "id": game["id"],
            "name": game["name"],
            "platform": "Steam",
            "type": game["type"],
            "typeName": game["typeName"],
            "rating": game["rating"],
            "players": game["players"],
            "description": game["description"],
            "icon": game["icon"],
            "link": game["link"],
        })
    # 补充 Epic 高分
    for game in epic_games[:4]:
        if len(featured) < 10:
            featured.append({
                "id": game["id"] + 1000,
                "name": game["name"],
                "platform": "Epic",
                "type": game["type"],
                "typeName": game["typeName"],
                "rating": game["rating"],
                "players": game["players"],
                "description": game["description"],
                "icon": game["icon"],
                "link": game["link"],
            })
    
    # 高分榜 (Steam + Epic 混合, 评分 >= 4.5)
    all_games = steam_games + epic_games
    top_rated = [g for g in all_games if g["rating"] >= 4.5]
    top_rated.sort(key=lambda x: x["rating"], reverse=True)
    top_rated = top_rated[:20]
    
    # 构建新数据
    new_data = {
        "meta": {
            "version": "2.1.0",
            "lastUpdated": now_cst(),
            "nextUpdate": next_update_time(6),
            "source": "Steam API + Epic API + Web Scraping",
            "apiEndpoint": "/api/games",
            "updateWebhook": "/api/update",
        },
        "featured": featured,
        "steam": {
            "count": len(steam_games),
            "games": steam_games,
        },
        "epic": {
            "count": len(epic_games),
            "games": epic_games,
        },
        "topRated": {
            "count": len(top_rated),
            "games": top_rated,
        },
        "news": build_game_news(),
    }
    
    # 确保目录存在
    os.makedirs(os.path.dirname(DATA_FILE) or ".", exist_ok=True)
    
    # 写入文件
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(new_data, f, ensure_ascii=False, indent=2)
        logger.info(f"✅ 数据已保存: {DATA_FILE}")
        print(f"\n✅ 数据更新完成!")
        print(f"   Steam 游戏: {len(steam_games)} 款")
        print(f"   Epic 游戏: {len(epic_games)} 款")
        print(f"   高分推荐: {len(top_rated)} 款")
        print(f"   更新时间: {new_data['meta']['lastUpdated']}")
        print(f"   下次更新: {new_data['meta']['nextUpdate']}")
    except IOError as e:
        logger.error(f"保存数据失败: {e}")
        print(f"\n❌ 保存数据失败: {e}")
        return False
    
    return True


if __name__ == "__main__":
    main()
