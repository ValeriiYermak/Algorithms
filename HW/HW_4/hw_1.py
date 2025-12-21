from collections import deque, defaultdict
import networkx as nx
import matplotlib.pyplot as plt


# =========================================================
# КЛАС ГРАФА (АЛГОРИТМ ЕДМОНДСА–КАРПА)
# =========================================================

class Graph:
    def __init__(self):
        self.graph = defaultdict(dict)

    def add_edge(self, u, v, capacity):
        self.graph[u][v] = capacity
        if u not in self.graph[v]:
            self.graph[v][u] = 0  # зворотне ребро

    def bfs(self, source, sink, parent):
        visited = set([source])
        queue = deque([source])

        while queue:
            u = queue.popleft()
            for v, cap in self.graph[u].items():
                if v not in visited and cap > 0:
                    visited.add(v)
                    parent[v] = u
                    if v == sink:
                        return True
                    queue.append(v)
        return False

    def edmonds_karp(self, source, sink):
        parent = {}
        max_flow = 0

        while self.bfs(source, sink, parent):
            path_flow = float("inf")
            v = sink
            while v != source:
                u = parent[v]
                path_flow = min(path_flow, self.graph[u][v])
                v = u

            v = sink
            while v != source:
                u = parent[v]
                self.graph[u][v] -= path_flow
                self.graph[v][u] += path_flow
                v = u

            max_flow += path_flow

        return max_flow


# =========================================================
# ПОБУДОВА ЛОГІСТИЧНОЇ МЕРЕЖІ
# =========================================================

g = Graph()
SOURCE, SINK = "S", "T"

terminals = ["TERMINAL 1", "TERMINAL 2"]
warehouses = ["Warehouse 1", "Warehouse 2", "Warehouse 3", "Warehouse 4"]
shops = [f"SHOP {i}" for i in range(1, 15)]

for t in terminals:
    g.add_edge(SOURCE, t, 100)

g.add_edge("TERMINAL 1", "Warehouse 1", 25)
g.add_edge("TERMINAL 1", "Warehouse 2", 20)
g.add_edge("TERMINAL 1", "Warehouse 3", 15)

g.add_edge("TERMINAL 2", "Warehouse 3", 15)
g.add_edge("TERMINAL 2", "Warehouse 4", 30)
g.add_edge("TERMINAL 2", "Warehouse 2", 10)

warehouse_shop_edges = [
    ("Warehouse 1", "SHOP 1", 15),
    ("Warehouse 1", "SHOP 2", 10),
    ("Warehouse 1", "SHOP 3", 20),
    ("Warehouse 2", "SHOP 4", 15),
    ("Warehouse 2", "SHOP 5", 10),
    ("Warehouse 2", "SHOP 6", 25),
    ("Warehouse 3", "SHOP 7", 20),
    ("Warehouse 3", "SHOP 8", 15),
    ("Warehouse 3", "SHOP 9", 10),
    ("Warehouse 4", "SHOP 10", 20),
    ("Warehouse 4", "SHOP 11", 10),
    ("Warehouse 4", "SHOP 12", 15),
    ("Warehouse 4", "SHOP 13", 5),
    ("Warehouse 4", "SHOP 14", 10)
]

for u, v, c in warehouse_shop_edges:
    g.add_edge(u, v, c)

for shop in shops:
    g.add_edge(shop, SINK, 100)


# =========================================================
# ЗБЕРЕЖЕННЯ ПОЧАТКОВИХ ЄМНОСТЕЙ
# =========================================================

original_cap = {(u, v): g.graph[u][v] for u in g.graph for v in g.graph[u]}


# =========================================================
# ОБЧИСЛЕННЯ МАКСИМАЛЬНОГО ПОТОКУ
# =========================================================

max_flow = g.edmonds_karp(SOURCE, SINK)
print(f"\nMaximum flow in the logistics network: {max_flow}\n")


# =========================================================
# ФОРМУВАННЯ ТАБЛИЦІ ПОТОКІВ
# =========================================================

print("Terminal | Shop | Actual Flow")
print("-" * 35)

terminal_shop_flow = defaultdict(int)

for terminal in terminals:
    for wh in warehouses:
        if (terminal, wh) in original_cap:
            flow_tw = original_cap[(terminal, wh)] - g.graph[terminal][wh]
            for shop in shops:
                if (wh, shop) in original_cap:
                    flow_ws = original_cap[(wh, shop)] - g.graph[wh][shop]
                    terminal_shop_flow[(terminal, shop)] += min(flow_tw, flow_ws)

for (terminal, shop), flow in terminal_shop_flow.items():
    if flow > 0:
        print(f"{terminal} | {shop} | {flow}")


# =========================================================
# ВІЗУАЛІЗАЦІЯ
# =========================================================

def visualize_flow(graph, original_cap):
    G = nx.DiGraph()
    edge_labels = {}

    for (u, v), cap in original_cap.items():
        if cap > 0:
            flow = cap - graph.graph[u][v]
            G.add_edge(u, v)
            edge_labels[(u, v)] = f"{flow}/{cap}"

    pos = nx.spring_layout(G, seed=42)
    plt.figure(figsize=(14, 14))

    nx.draw(G, pos, with_labels=True, node_size=2000,
            node_color="lightblue", font_size=7, arrows=True)

    nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels, font_size=7)
    plt.title("Logistics Network: Actual Flow / Capacity")
    plt.show()


visualize_flow(g, original_cap)


# =========================================================
# АНАЛІЗ ТА ПІДСУМКОВА ІНФОРМАЦІЯ
# =========================================================

print("\n================ SUMMARY ANALYSIS ================\n")

# ---------- 1. Потік від терміналів ----------
terminal_flow = defaultdict(int)

for terminal in terminals:
    for wh in warehouses:
        if (terminal, wh) in original_cap:
            flow = original_cap[(terminal, wh)] - g.graph[terminal][wh]
            terminal_flow[terminal] += flow

max_terminal = max(terminal_flow, key=terminal_flow.get)

print("1. Terminal flow contribution:")
for t, f in terminal_flow.items():
    print(f"   {t}: {f} units")

print(f"\n   ▶ Terminal with the highest contribution: {max_terminal}\n")


# ---------- 2. Маршрути з мінімальною пропускною здатністю ----------
min_capacity = min(
    cap for (u, v), cap in original_cap.items()
    if cap > 0 and u not in shops and v not in terminals
)

bottleneck_routes = [
    (u, v, cap)
    for (u, v), cap in original_cap.items()
    if cap == min_capacity
]

print("2. Routes with the smallest capacity:")
for u, v, cap in bottleneck_routes:
    print(f"   {u} → {v} (capacity: {cap})")

print("   ▶ These routes limit the total achievable flow.\n")


# ---------- 3. Магазини з найменшим постачанням ----------
shop_flow = defaultdict(int)

for shop in shops:
    flow = original_cap[(shop, SINK)] - g.graph[shop][SINK]
    shop_flow[shop] = flow

min_shop = min(shop_flow, key=shop_flow.get)

print("3. Shop supply analysis:")
for shop, flow in shop_flow.items():
    print(f"   {shop}: {flow} units")

print(f"\n   ▶ Shop with the lowest supply: {min_shop}")
print("   ▶ Increasing capacity of warehouse → shop routes can improve supply.\n")


# ---------- 4. Вузькі місця (повністю насичені ребра) ----------
bottlenecks = []

for (u, v), cap in original_cap.items():
    if cap > 0 and g.graph[u][v] == 0:
        bottlenecks.append((u, v, cap))

print("4. Bottlenecks (fully saturated routes):")
for u, v, cap in bottlenecks:
    print(f"   {u} → {v} (capacity: {cap}, fully used)")

print("\n   ▶ Eliminating these bottlenecks would increase network efficiency.")

print("\n=================================================\n")
