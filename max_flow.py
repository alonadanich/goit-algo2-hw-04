from collections import defaultdict, deque

# 1. ОПИС ГРАФА (ВЕРШИНИ ТА ПРОПУСКНІ ЗДАТНОСТІ) 

# Ми будемо використовувати короткі технічні позначення:
# T1, T2 – термінал 1, 2
# W1..W4 – склади 1..4
# M1..M14 – магазини 1..14
# S – суперджерело, T – суперсток (потрібні тільки для алгоритму)

capacity = defaultdict(lambda: defaultdict(int))


def add_edge(u, v, c):
    """Додаємо орієнтоване ребро u -> v з пропускною здатністю c."""
    capacity[u][v] = c


# 1) Ребра від терміналів до складів
add_edge("T1", "W1", 25)
add_edge("T1", "W2", 20)
add_edge("T1", "W3", 15)

add_edge("T2", "W3", 15)
add_edge("T2", "W4", 30)
add_edge("T2", "W2", 10)

# 2) Ребра від складів до магазинів
add_edge("W1", "M1", 15)
add_edge("W1", "M2", 10)
add_edge("W1", "M3", 20)

add_edge("W2", "M4", 15)
add_edge("W2", "M5", 10)
add_edge("W2", "M6", 25)

add_edge("W3", "M7", 20)
add_edge("W3", "M8", 15)
add_edge("W3", "M9", 10)

add_edge("W4", "M10", 20)
add_edge("W4", "M11", 10)
add_edge("W4", "M12", 15)
add_edge("W4", "M13", 5)
add_edge("W4", "M14", 10)

# 2. ДОДАЄМО СУПЕРДЖЕРЕЛО ТА СУПЕРСТІК 

S = "S"  # суперджерело
T = "T"  # суперсток

# Від S до терміналів ставимо ємності = сумі їх вихідних ребер
sum_T1 = sum(capacity["T1"].values())  # 25+20+15 = 60
sum_T2 = sum(capacity["T2"].values())  # 15+30+10 = 55

add_edge(S, "T1", sum_T1)
add_edge(S, "T2", sum_T2)

# Від магазинів до T ставимо ємність = сумі вхідних у магазин ребер
for i in range(1, 15):
    m = f"M{i}"
    incoming = 0
    for u in capacity:
        incoming += capacity[u].get(m, 0)
    if incoming > 0:
        add_edge(m, T, incoming)

# 3. АЛГОРИТМ ЕДМОНДСА–КАРПА 


def edmonds_karp(capacity, source, sink):
    """
    Реалізація алгоритму Едмондса–Карпа.
    Повертає: (max_flow, flow_dict, augmenting_paths)
    """
    # Створюємо залишкову мережу
    residual = defaultdict(lambda: defaultdict(int))
    for u in capacity:
        for v, c in capacity[u].items():
            residual[u][v] += c
            residual[v]  # щоб ключ існував

    max_flow = 0
    augmenting_paths = []  # список (шлях, пропускна здатність)

    while True:
        # BFS для пошуку найкоротшого (за кількістю ребер) шляху з source до sink
        parent = {source: None}
        queue = deque([source])

        while queue and (sink not in parent):
            u = queue.popleft()
            for v, cap_uv in residual[u].items():
                if cap_uv > 0 and v not in parent:
                    parent[v] = u
                    queue.append(v)

        # Якщо шляху до sink немає – алгоритм закінчився
        if sink not in parent:
            break

        # Знаходимо мінімальну вільну пропускну здатність (bottleneck) на знайденому шляху
        path = []
        v = sink
        bottleneck = float("inf")
        while parent[v] is not None:
            u = parent[v]
            bottleneck = min(bottleneck, residual[u][v])
            path.append(v)
            v = u
        path.append(source)
        path = list(reversed(path))

        # Оновлюємо залишкову мережу (додаємо потік)
        v = sink
        while parent[v] is not None:
            u = parent[v]
            residual[u][v] -= bottleneck
            residual[v][u] += bottleneck
            v = u

        max_flow += bottleneck
        augmenting_paths.append((path, bottleneck))

    # Відновлюємо фактичні потоки по ребрах з початкових ємностей і залишкових
    flow = defaultdict(lambda: defaultdict(int))
    for u in capacity:
        for v, c in capacity[u].items():
            used = c - residual[u][v]
            if used > 0:
                flow[u][v] = used

    return max_flow, flow, augmenting_paths


#  4. ЗАПУСК АЛГОРИТМУ 

max_flow, flow_dict, aug_paths = edmonds_karp(capacity, S, T)

print("Максимальний сумарний потік з терміналів до магазинів:", max_flow, "одиниць\n")

print("Кроки алгоритму (augmenting-шляхи):")
for i, (path, f) in enumerate(aug_paths, start=1):
    print(f"Крок {i}: шлях {path}, додали потік = {f}")

# 5. ОБЧИСЛЮЄМО ПОТІК 'ТЕРМІНАЛ → МАГАЗИН' 

terminals = ["T1", "T2"]
shops = [f"M{i}" for i in range(1, 15)]

# Для кожного шляху виду S -> Ti -> Wj -> Mk -> T
# додаємо f до пари (Ti, Mk)
terminal_shop_flow = {t: {m: 0 for m in shops} for t in terminals}

for path, f in aug_paths:
    t_node = path[1]  # T1 або T2
    m_node = path[-2]  # остання перед T – це магазин
    if t_node in terminals and m_node in shops:
        terminal_shop_flow[t_node][m_node] += f

# Виводимо табличку
name_term = {"T1": "Термінал 1", "T2": "Термінал 2"}

print("\nТаблиця потоків 'Термінал – Магазин':\n")
print(f"{'Термінал':<12} {'Магазин':<12} {'Потік (од.)':<10}")
print("-" * 36)
for t in terminals:
    for m in shops:
        flow_val = terminal_shop_flow[t][m]
        print(f"{name_term[t]:<12} Магазин {m[1:]:<4} {flow_val:<10}")

# Також підсумуємо потік по кожному терміналу та магазину
total_per_terminal = {t: sum(terminal_shop_flow[t].values()) for t in terminals}
total_per_shop = {
    m: terminal_shop_flow["T1"][m] + terminal_shop_flow["T2"][m] for m in shops
}

print("\nСумарний потік з кожного термінала:")
for t in terminals:
    print(f"{name_term[t]}: {total_per_terminal[t]} од.")

print("\nСумарний потік у кожен магазин:")
for m in shops:
    print(f"Магазин {m[1:]}: {total_per_shop[m]} од.")
