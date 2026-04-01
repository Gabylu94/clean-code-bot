import json

data = []

def add(n, e, a):
    for i in data:
        if i['email'] == e:
            print("already exists")
            return
    if a < 0 or a > 150:
        print("bad age")
        return
    if "@" not in e:
        print("bad email")
        return
    data.append({"name": n, "email": e, "age": a})
    print("added")

def remove(e):
    for i in range(len(data)):
        if data[i]['email'] == e:
            data.pop(i)
            print("removed")
            return
    print("not found")

def find(e):
    for i in data:
        if i['email'] == e:
            return i
    return None

def save(f):
    fh = open(f, 'w')
    fh.write(json.dumps(data))
    fh.close()

def load(f):
    global data
    fh = open(f, 'r')
    data = json.loads(fh.read())
    fh.close()

def stats():
    total = len(data)
    if total == 0:
        return {"total": 0, "avg_age": 0}
    s = 0
    for i in data:
        s += i['age']
    return {"total": total, "avg_age": s / total}
