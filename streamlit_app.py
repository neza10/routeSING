import streamlit as st

st.title("🎈 My new app")
st.write(
    "Let's start building! For help and inspiration, head over to [docs.streamlit.io](https://docs.streamlit.io/)."
)
import csv
NETWORK_CSV = """Orchard,Dhoby Ghaut,3
Orchard,Newton,3
Newton,Dhoby Ghaut,3
Newton,Little India,4
Dhoby Ghaut,Little India,3
Dhoby Ghaut,City Hall,2
Dhoby Ghaut,Bugis,4
Little India,Bugis,4
City Hall,Bugis,2
City Hall,Marina Bay,3
Bugis,Marina Bay,5
City Hall,Raffles Place,2
Raffles Place,Marina Bay,2
Newton,Novena,2
Novena,Toa Payoh,3
Toa Payoh,Bishan,4
Bishan,Ang Mo Kio,3
Ang Mo Kio,Yishun,8
Yishun,Woodlands,10
Little India,Farrer Park,2
Farrer Park,Serangoon,8
Bishan,Serangoon,9
Serangoon,Paya Lebar,10
Bugis,Promenade,3
Promenade,Bayfront,2
Bayfront,Marina Bay,2
Bugis,Paya Lebar,9
Paya Lebar,Tanah Merah,10
Tanah Merah,Changi Airport,8
Raffles Place,Outram Park,5
Outram Park,HarbourFront,4
Outram Park,Buona Vista,10
Buona Vista,Jurong East,10"""


def load_network(data):
    edges = {}
    reader = csv.reader(data.splitlines())
    for row in reader:
        if len(row) != 3:
            continue                       
        try:
            edges[(row[0].strip(), row[1].strip())] = float(row[2])
        except ValueError:
            continue
    return edges


BASELINE_EDGES=load_network(NETWORK_CSV) 
STATIONS = []
for (a, b) in BASELINE_EDGES:
    if a not in STATIONS:
        STATIONS.append(a)
    if b not in STATIONS:
        STATIONS.append(b)
STATIONS.sort()

LINKS = list(BASELINE_EDGES.keys())    # numbered list of links for the menu

traffic = {}       # traffic multiplier, example {("Orchard", "Newton"): 3.0}
closed = []        # links that are closed in an emergency
history = []       # searches done in this session


# 2. Functions for the algorithm
def get_current_edges():
    edges = {}
    for link in BASELINE_EDGES:
        if link in closed:
            continue
        t = BASELINE_EDGES[link]
        if link in traffic:
            t = t * traffic[link]
        edges[link] = t
    return edges


def build_graph(edges):
    graph = {}
    for s in STATIONS:
        graph[s] = {}
    for (a, b) in edges:
        graph[a][b] = edges[a, b]
        graph[b][a] = edges[a, b]
    return graph


def dijkstra(graph, source, target):
    dist = {}
    prev = {}
    for s in graph:
        dist[s] = 999999
        prev[s] = None
    dist[source] = 0
    unvisited = list(graph.keys())

    while len(unvisited) > 0:
        current = unvisited[0]
        for s in unvisited:
            if dist[s] < dist[current]:
                current = s
        if dist[current] == 999999:
            break         
        unvisited.remove(current)
        if current == target:
            break
        for n in graph[current]:
            new_dist = dist[current] + graph[current][n]
            if new_dist < dist[n]:
                dist[n] = new_dist
                prev[n] = current

    if dist[target] == 999999:
        return [], None

    path = []
    node = target
    while node is not None:
        path.append(node)
        node = prev[node]
    path.reverse()
    return path, dist[target]
# 3. Functions for the menu
def show_stations () :
    print ("\nStations:")
    for i in range(len(STATIONS)):
        print (str(i + 1) rjust(2) + ". " + STATIONS[i].1just(16), end="") 
        if (i + 1) % 3 == 0:
            print ()
def pick_station (message) :
while True:
ans = input (message) .strip()
if ans.isdigit() and 1 <= int(ans) <= len(STATIONS):
return STATIONS[int(ans) - 1]
for s in STATIONS: if s.lower() == ans.lower():
return s
print ("Station not found, try again.")
def find_route () :
show_stations ()
origin = pick_station ("Starting station (number or name) : ")
destination = pick_station ("Destination station (number or name) : ")
    print("\n" + "=" * 50)
    print("SHORTEST ROUTE")
    print("=" * 50)
    print(" From :", origin)
    print(" To   :", destination)
    print("-" * 50)

    if origin == destination:
        print(" Start and destination are the same!")
        print("=" * 50)
        return

    graph = build_graph(get_current_edges())
    path, total = dijkstra(graph, origin, destination)

    if path == []:
        print(" No route available right now!")
        print("=" * 50)
        return

    running = 0
    for i in range(len(path) - 1):
        a = path[i]
        b = path[i + 1]
        t = graph[a][b]
        running = running + t
        print(" ", (a + " -> " + b).ljust(32), str(round(t, 1)).rjust(5), "min  (total: " + str(round(running, 1)) + ")")

    print("-" * 50)
    print(" Route :", " -> ".join(path))
    print(" Stops :", len(path))
    print(" Shortest time :", round(total, 1), "minutes")

    base_total = dijkstra(build_graph(BASELINE_EDGES), origin, destination)
    if round(total, 1) != round(base_total, 1):
        print(" Normal time   :", round(base_total, 1), "minutes")
        print(" Extra delay   :", round(total - base_total, 1), "minutes")
    print("=" * 50)

    history.append(origin + " -> " + destination + " : " + str(round(total, 1)) + " min")


def show_connections():
    print("\nDirect connections:")
    for i in range(len(LINKS)):
        a = LINKS[i][0]
        b = LINKS[i][1]
        status = ""
        if LINKS[i] in closed:
            status = "  [CLOSED]"
        elif LINKS[i] in traffic:
            status = "  [traffic " + str(traffic[LINKS[i]]) + "x]"
        print(str(i + 1).rjust(2) + ". " + (a + " <-> " + b).ljust(34) + str(BASELINE_EDGES[LINKS[i]]).rjust(5) + " min" + status)


def pick_link():
    show_connections()
    try:
        n = int(input("Enter link number: "))
        if 1 <= n <= len(LINKS):
            return LINKS[n - 1]
    except ValueError:
        pass
    print("Invalid link number!")
    return None


def add_traffic():
    link = pick_link()
    if link is None:
        return
    try:
        m = float(input("Enter traffic multiplier (1 to 10): "))
        if 1 <= m <= 10:
            traffic[link] = m
            print("Traffic updated.")
            return
    except ValueError:
        pass
    print("Invalid input!")


def close_or_open_link():
    link = pick_link()
    if link is None:
        return
    if link in closed:
        closed.remove(link)
        print("Link is open again.")
    else:
        closed.append(link)
        print("Link", link[0], "<->", link[1], "is now CLOSED.")


def reset_network():
    traffic.clear()
    closed.clear()
    print("All traffic and closures cleared.")


def show_history():
    if len(history) == 0:
        print("\nNo searches done yet.")
        return
    print("\nSearches in this session:")
    for i in range(len(history)):
        print(" ", i + 1, ".", history[i])

print ("\n--
- - MENU
----"）

print ("l. Find shortest route")

print ("2. Show all stations")

print ("3. Show all connections")

print ("4. Add traffic on a link")

print ("5. Close / reopen a link (emergency)")

print ("6. Clear all traffic and closures")

print ("7. Show search history")
print ("8. Exit")

choice
= input ("Enter your choice: ")
# 4. Main menu
print ("="
* 50)
print ("
routeSNG - MRT Shortest Route Finder")
print ("=" * 50)
print (len (STATIONS), "stations and", len (LINKS), "connections loaded.")
while True:
    if choice == "1":
        find route ()
    elif choice == "2":
        show_stations ()
    elif choice == "3":
        show_connections ()
    elif choice == "4":
        add traffic ()
    elif choice == "5":
        close_or_open_link()
    elif choice == "6":
        reset_network()
    elif choice == "7":
        show_history()
    elif choice == "8":
        print("Thank you for using routeSNG!")
        break
    else:
        print("wrong choice,try again")

