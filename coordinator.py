from flask import Flask, jsonify, request

app = Flask(__name__)

workers = {"127.0.0.1": {"status": "free", "clients": []}}


@app.route("/register_worker", methods=["POST"])
def register_worker():
    ip = request.remote_addr
    if ip not in workers:
        workers[ip] = {"status": "free", "clients": []}
    return jsonify({"message": f"Worker {ip} registered!"})


@app.route("/register_client", methods=["POST"])
def register_client():
    client_ip = request.remote_addr
    # Assign first free worker
    for wip, info in workers.items():
        if info["status"] == "free":
            info["clients"].append(client_ip)
            info["status"] = "busy"
            return jsonify({"assigned_worker": wip})
    return jsonify({"error": "No free workers"}), 503


@app.route("/unregister_client", methods=["POST"])
def unregister_client():
    client_ip = request.remote_addr
    for wip, info in workers.items():
        if client_ip in info["clients"]:
            info["clients"].remove(client_ip)
            if not info["clients"]:
                info["status"] = "free"
            return jsonify({"message": f"Client {client_ip} removed!"})
    return jsonify({"message": "Client not found"})


@app.route("/status")
def status():
    return jsonify(workers)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
