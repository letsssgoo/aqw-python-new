import pathlib
import threading


def launch(data_dir, static_dir):
    from api import start_server

    root = pathlib.Path(__file__).resolve().parent
    server = start_server(port=0, host="127.0.0.1", data_dir=data_dir, engine_root=root, static_dir=static_dir)
    thread = threading.Thread(target=server.serve_forever, kwargs={"poll_interval": 0.5}, daemon=True)
    thread.start()
    return int(server.server_address[1])
