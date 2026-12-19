import json
import pathlib
import sys

sys.stdout.reconfigure(encoding="utf-8")
DS = pathlib.Path(r"E:\GPT-SoVITS\dataset\voice_1219")
p = DS / "abstract_script.json"
data = json.loads(p.read_text(encoding="utf-8"))
data["records"].update({
    "MEIMAO-013": [
        {"zh": "MEIMAO-A 的伟大之处，不在于做了多少功能，而在于把四件 Windows 桌面工具磨成了能长期维护的样子：FolderGuard 守住文件夹的门，ShutdownTimer（时序）从定时关机长成系统工具箱，SysKit 把修电脑的小工具收进一个窗口，python-toolbox 用四个模块处理零碎小事。它们都不大，却各自解决了一个真实的问题，并且把边界写在说明里。", "en": "The greatness of Mei Mao A is not how many features it ships, but how four Windows desktop tools were polished until they could be maintained for years. Folder Guard guards the door of a folder, Shutdown Timer grew from scheduled shutdown into a system toolbox, Sys Kit gathers repair tools into one window, and Python Toolbox handles small everyday tasks in four modules. None of them is large, yet each solves a real problem, and each states its limits openly."},
        {"zh": "这些作品有一个共同点：先解决一个小问题，再把周边问题一并收进来，权限、恢复与失效后果分别处理。它们代表了 MEIMAO-A 对「伟大」的定义——不是喧哗，而是可靠地长期存在。", "en": "They share one habit: solve one small problem first, then bring the surrounding problems in. Permissions, recovery, and failure consequences are handled separately. That is how Mei Mao A defines greatness: not noise, but being reliably there for a long time."},
    ],
    "MEIMAO-014": [
        {"zh": "MEIMAOA 是 MEIMAO-A 的主要开发者，也是那个把工作台塞满的人。自 2026 年 2 月起，他的个人账户公开了十余个仓库，横跨 C#/.NET、Unity 与团结引擎、Python：游戏、启动器、系统工具与一次性实验并排摆放。FolderGuard 与 ShutdownTimer 的骨架出自他手，而一些原本只是玩票的实验，后来被正式收编进组织产品线。", "en": "Mei Mao A is the lead developer of the organization, and the one who keeps the workbench full. Since February twenty twenty-six, his personal account has published more than ten repositories spanning C sharp and dot net, Unity and Tuanjie Engine, and Python: games, launchers, system tools, and one-off experiments side by side. He built the skeleton of Folder Guard and Shutdown Timer, and several experiments that began as side projects were later adopted into the official product line."},
        {"zh": "他的伟大不是完美，而是持续施工：同一双手既能写安全工具的权限逻辑，也能在游戏里调贪吃蛇的手感。", "en": "His greatness is not perfection but constant construction: the same hands that write the permission logic of a security tool also tune the feel of a snake game."},
    ],
    "MEIMAO-015": [
        {"zh": "LUMU 于 2026 年 10 月加入，负责游戏与启动器方向。公开记录只有两条，但展开来相当热闹：SnakeLauncherWPF 是启动器，SnakeGame 用 Unity/团结引擎做出五种贪吃蛇模式，还塞进了明日方舟式的 3D 塔防；此外还有 Python 版多模式贪吃蛇与一个简易关机定时器。他的代码偏重可玩性与工程完整度，为组织主线的安全工具补上了轻松的一角。", "en": "Lumu joined in October twenty twenty-six and works on games and launchers. There are only two public records, but they open into something lively: Snake Launcher W P F is a launcher, and Snake Game, built with Unity and Tuanjie Engine, offers five snake modes and even an Arknights style three D tower defense. There are also a multi-mode snake game in Python and a simple shutdown timer. His code favors playability and engineering completeness, adding a lighter corner to the organization's line of security tools."},
        {"zh": "伟大不必总是严肃：有人守住文件夹，有人让贪吃蛇在塔防里再活一次。", "en": "Greatness does not have to be serious: someone guards the folders, and someone lets the snake live again inside a tower defense."},
    ],
    "MEIMAO-016": [
        {"zh": "伟大不是一个人的事。MEIMAO-A 负责命名与边界，MEIMAOA 负责把想法写成代码，LUMU 负责让作品好玩起来：FolderGuard 与 ShutdownTimer 通过守护进程联动，安全工具与游戏作品在同一张工作台上互为补集。合作现场里还有一份未竟清单：被四次否决的吉祥物、凌晨两点的「幽灵」、永远被推迟的 23:59 关机，以及作为反面教材保留的 FileProtectorGUI。", "en": "Greatness is not a solo act. Mei Mao A keeps the naming and the boundaries, Mei Mao A the developer writes the ideas into code, and Lumu makes the works fun to use. Folder Guard and Shutdown Timer are linked through a daemon process, and security tools and games complement each other on the same workbench. There is also an unfinished list: a mascot rejected four times, the ghost at two in the morning, a shutdown at twenty-three fifty-nine that is always postponed, and File Protector G U I kept as a cautionary sample."},
        {"zh": "把这些放在一起看，MEIMAO-A 的伟大清单其实很朴素：让工具可靠，让作品可玩，让每一项能力都知道自己的边界。", "en": "Seen together, the great list of Mei Mao A is plain: make tools reliable, make works playable, and let every capability know its own boundaries."},
    ],
})
data["kicked"] = [
    {"zh": "访问终止。管理员已终止你的访问。", "en": "Access terminated. Your access has been terminated by the administrator."},
    {"zh": "管理员恢复该设备后，访问即可继续。", "en": "Access will resume once the administrator restores this device."},
]
data["blacklisted"] = [
    {"zh": "无权访问。该设备已被管理员列入黑名单。", "en": "No access. This device has been blacklisted by the administrator."},
    {"zh": "请联系终端管理员恢复访问。", "en": "Contact the terminal administrator to restore access."},
]
p.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
print("script records:", len(data["records"]), "extras:", [k for k in data if k != "records"])
