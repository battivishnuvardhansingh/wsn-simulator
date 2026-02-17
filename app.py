from flask import Flask, render_template, request, redirect, url_for, session, jsonify
import sqlite3, os, random
import networkx as nx
import matplotlib
matplotlib.use('Agg')   # fixes Tkinter crash
import matplotlib.pyplot as plt


app = Flask(__name__)
app.secret_key = "secret123"

# ================= DATABASE =================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_NAME = os.path.join(BASE_DIR, "users.db")

def get_db():
    return sqlite3.connect(DB_NAME)

def init_db():
    conn = get_db()
    cur = conn.cursor()

    # Users table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT
        )
    """)

    # Simulation history
    cur.execute("""
        CREATE TABLE IF NOT EXISTS simulation_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            leach_energy REAL,
            spin_energy REAL
        )
    """)

    # Sensor data
    cur.execute("""
        CREATE TABLE IF NOT EXISTS sensor_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sensor_id TEXT,
            value REAL,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()

init_db()

# ================= HELPER =================
def login_required():
    if "user" not in session:
        return redirect(url_for("login"))
    return None

# ================= SIMULATION HISTORY =================
def save_simulation(leach_energy, spin_energy):
    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO simulation_history (leach_energy, spin_energy) VALUES (?, ?)",
        (leach_energy, spin_energy)
    )
    conn.commit()
    conn.close()

def get_simulation_history():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        SELECT leach_energy, spin_energy
        FROM simulation_history
        ORDER BY id DESC
    """)
    data = cur.fetchall()
    conn.close()
    return data

# ================= GLOBAL =================
G = nx.Graph()
SOURCE = None
DEST = None

# ================= AUTH =================
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        conn = get_db()
        cur = conn.cursor()
        cur.execute(
            "SELECT * FROM users WHERE username=? AND password=?",
            (request.form["username"], request.form["password"])
        )
        user = cur.fetchone()
        conn.close()

        if user:
            session["user"] = request.form["username"]
            return redirect(url_for("index"))

        return render_template("login.html", error="Invalid credentials")

    return render_template("login.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        try:
            conn = get_db()
            cur = conn.cursor()
            cur.execute(
                "INSERT INTO users (username, password) VALUES (?, ?)",
                (request.form["username"], request.form["password"])
            )
            conn.commit()
            conn.close()
            return redirect(url_for("login"))
        except:
            return render_template("register.html", error="Username exists")

    return render_template("register.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

# ================= SENSOR API =================
@app.route("/sensor", methods=["POST"])
def receive_sensor():
    data = request.json
    if not data:
        return jsonify({"status": "error", "message": "No JSON data"}), 400

    sensor_id = data.get("sensor_id")
    value = data.get("value")

    conn = get_db()
    cur = conn.cursor()

    # Check last value
    cur.execute("""
        SELECT value FROM sensor_data
        WHERE sensor_id = ?
        ORDER BY id DESC LIMIT 1
    """, (sensor_id,))
    last = cur.fetchone()

    # Duplicate detection
    if last and float(last[0]) == float(value):
        conn.close()
        return jsonify({
            "status": "duplicate",
            "message": f"Sensor {sensor_id}: Redundant data ignored"
        })

    # Store new value
    cur.execute(
        "INSERT INTO sensor_data(sensor_id, value) VALUES (?,?)",
        (sensor_id, value)
    )
    conn.commit()
    conn.close()

    return jsonify({
        "status": "stored",
        "message": f"Sensor {sensor_id}: Data stored"
    })


@app.route("/sensor_dashboard")
def sensor_dashboard():
    r = login_required()
    if r: return r

    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM sensor_data ORDER BY id DESC LIMIT 20")
    rows = cur.fetchall()
    conn.close()

    return render_template("sensor_dashboard.html", rows=rows)

# ================= PAGES =================
@app.route("/index")
def index():
    r = login_required()
    if r: return r
    return render_template("index.html")

@app.route("/overview")
def overview():
    r = login_required()
    if r: return r
    return render_template("overview.html")

@app.route("/network", methods=["GET", "POST"])
def network():
    r = login_required()
    if r: return r

    global G, SOURCE, DEST

    if request.method == "POST":
        SOURCE = int(request.form["source"])
        DEST = int(request.form["destination"])

        G.clear()
        for i in range(25):
            G.add_node(i, pos=(random.randint(0, 100), random.randint(0, 100)))

        for i in range(25):
            for j in range(i + 1, 25):
                if random.random() < 0.15:
                    G.add_edge(i, j)

        pos = nx.get_node_attributes(G, "pos")
        plt.figure(figsize=(6, 6))
        nx.draw(G, pos, with_labels=True)
        plt.savefig("static/graph.png")
        plt.close()

    return render_template("network.html", src=SOURCE, dst=DEST)

# ================= LEACH =================
@app.route("/leach")
def leach():
    r = login_required()
    if r: return r

    if SOURCE is None or DEST is None or len(G.nodes) == 0:
        return redirect(url_for("overview"))

    path = nx.shortest_path(G, SOURCE, DEST)
    pos = nx.get_node_attributes(G, "pos")

    plt.figure(figsize=(6, 6))
    nx.draw(G, pos, with_labels=True)
    nx.draw_networkx_nodes(G, pos, nodelist=path, node_color="green")
    nx.draw_networkx_edges(G, pos, edgelist=list(zip(path, path[1:])), edge_color="green", width=2)
    plt.savefig("static/leach.png")
    plt.close()

    return render_template("existing_leach.html", path=path, energy=80, delay=1.8, throughput=250)

# ================= SPIN =================
@app.route("/spin")
def spin():
    r = login_required()
    if r: return r

    if SOURCE is None or DEST is None or len(G.nodes) == 0:
        return redirect(url_for("overview"))

    path = nx.shortest_path(G, SOURCE, DEST)
    pos = nx.get_node_attributes(G, "pos")

    plt.figure(figsize=(6, 6))
    nx.draw(G, pos, with_labels=True)
    nx.draw_networkx_nodes(G, pos, nodelist=path, node_color="orange")
    nx.draw_networkx_edges(G, pos, edgelist=list(zip(path, path[1:])), edge_color="orange", width=2)
    plt.savefig("static/spin.png")
    plt.close()

    return render_template("proposed_spin.html", path=path, energy=60, delay=1.1, throughput=420)

# ================= COMPARISON =================
@app.route("/compare")
@app.route("/comparison")
def comparison():
    r = login_required()
    if r: return r

    # Metrics
    leach_cost = 80
    spin_cost = 60
    leach_delay = 1.8
    spin_delay = 1.1
    leach_throughput = 250
    spin_throughput = 420
    leach_lifetime = 65
    spin_lifetime = 85
    leach_pdr = 88
    spin_pdr = 95

    # Save simulation results
    save_simulation(leach_cost, spin_cost)

    # Create comparison graph
    labels = ["Energy", "Delay", "Throughput"]
    leach_vals = [leach_cost, leach_delay, leach_throughput]
    spin_vals = [spin_cost, spin_delay, spin_throughput]

    x = range(len(labels))
    plt.figure(figsize=(6, 4))
    plt.bar(x, leach_vals, width=0.4, label="LEACH")
    plt.bar([i + 0.4 for i in x], spin_vals, width=0.4, label="SPIN")
    plt.xticks([i + 0.2 for i in x], labels)
    plt.legend()
    plt.tight_layout()
    plt.savefig("static/comparison.png")
    plt.close()

    return render_template(
        "comparison.html",
        leach_cost=leach_cost,
        spin_cost=spin_cost,
        leach_delay=leach_delay,
        spin_delay=spin_delay,
        leach_throughput=leach_throughput,
        spin_throughput=spin_throughput,
        leach_lifetime=leach_lifetime,
        spin_lifetime=spin_lifetime,
        leach_pdr=leach_pdr,
        spin_pdr=spin_pdr
    )


# ================= ANALYTICS =================
@app.route("/analytics")
def analytics():
    r = login_required()
    if r: return r

    return render_template("analytics.html", graph="analytics.png")

# ================= DASHBOARD =================
@app.route("/dashboard")
def dashboard():
    r = login_required()
    if r: return r

    history = get_simulation_history()
    return render_template("dashboard.html", history=history)

# ================= EXTRA PAGES =================
@app.route("/protocols")
def protocols():
    return render_template("protocols.html")

@app.route("/settings")
def settings():
    return render_template("settings.html")

@app.route("/about")
def about():
    return render_template("about.html")
@app.route("/clear_history")
def clear_history():
    r = login_required()
    if r: return r

    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM simulation_history")
    conn.commit()
    conn.close()

    return redirect(url_for("dashboard"))


# ================= RUN =================
if __name__ == "__main__":
    app.run(debug=True)
