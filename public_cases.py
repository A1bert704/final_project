def agent(name, skills=None, capacity=1, delay=2, cost=2):
    return dict(id=name, skills=skills or ["math"], capacity=capacity, delay=delay, cost=cost)


def task(name, skill="math", deadline=20, deps=None, target=None):
    return dict(id=name, skill=skill, deadline=deadline, deps=deps or [], target=target)


def event(kind, time=0, **fields):
    return dict(type=kind, time=time, **fields)


def register(a, time=0):
    return event("register", time, agent=a)


def request(t, time=0):
    return event("request", time, task=t)


def cases():
    a, b = agent("A"), agent("B")
    x, y = task("x"), task("y")
    ra, rb, rx, ry = register(a), register(b), request(x), request(y)
    off = event("offline", 1, id="A")
    cancel = event("cancel", 1, id="x")
    def search(skill="math", target=None):
        return event("discover", skill=skill, target=target)
    # 每条记录使用全新会话，expected 是每个事件后的动作或快照。
    def start(t="x", node="A"):
        return [["start", t, node]]
    def state(nodes, waiting=None, active=None):
        return {"online": nodes, "waiting": waiting or [], "active": active or {}}
    snap = event("snapshot", 1)
    done = event("done", 2, id="x", agent="A")
    def case(label, events, result, mode="static"):
        return label, events, result, mode
    return [
        case("注册", [ra,snap], state(["A"])),
        case("重复注册", [ra,ra,snap], state(["A"])),
        case("下线", [ra,off,snap], state([])),
        case("恢复", [ra,off,register(a,2),event("snapshot",2)], state(["A"])),
        case("按ID", [ra,rb,search(target="B")], [["found",["B"]]]),
        case("按能力", [rb,ra,search()], [["found",["A","B"]]]),
        case("能力缺失", [ra,search("code")], [["found",[]]]),
        case("能力变化", [ra,register(agent("A",["code"])),search()], [["found",[]]]),
        case("转发", [ra,rx], start()),
        case("关联结果", [ra,rx,done], [["result","x"]]),
        case("指定接收端", [ra,rb,request(task("x",target="B"))], start(node="B")),
        case("无路由", [ra,request(task("x","code"))], [["reject","x"]]),
        case("并发关联", [ra,rb,rx,ry,event("done",2,id="y",agent="B")], [["result","y"]]),
        case("静态排序", [rb,ra,rx], start()),
        case("最小负载", [register(agent("A",capacity=2)),rb,rx,ry], start("y","B"),"least_load"),
        case("轮询", [ra,rb,rx,done,request(y,3)], start("y","B"),"round_robin"),
        case("自主策略唯一可用", [rb,rx], start(node="B"),"custom"),
        case("满载排队", [ra,rx,ry,snap], state(["A"],["y"],{"x":"A"})),
        case("释放再调度", [ra,rx,ry,done], [["result","x"],["start","y","A"]]),
        case("容量为二", [register(agent("A",capacity=2)),rx,ry], start("y")),
        case("释放归属", [ra,rb,rx,ry,done,event("snapshot",2)], state(["A","B"],[],{"y":"B"})),
        case("等待前驱", [ra,rb,rx,request(task("y",deps=["x"])),snap], state(["A","B"],["y"],{"x":"A"})),
        case("串行唤醒", [ra,rx,request(task("y",deps=["x"])),done], [["result","x"],["start","y","A"]]),
        case("并行汇合", [ra,rb,rx,ry,request(task("z",deps=["x","y"])),done,event("done",3,id="y",agent="B")], [["result","y"],["start","z","A"]]),
        case("超时", [ra,request(task("x",deadline=1)),event("tick",1)], [["expire","x"]]),
        case("取消", [ra,rx,cancel], [["cancelled","x"]]),
        case("故障改路", [ra,rb,rx,off], start(node="B")),
        case("重复请求", [ra,rx,rx], []),
        case("运行快照", [ra,rb,rx,snap], state(["A","B"],[],{"x":"A"})),
        case("过期回执", [ra,rb,rx,off,done,event("done",3,id="x",agent="B")], [["result","x"]])
    ]
