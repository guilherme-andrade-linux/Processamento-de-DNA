"""Servidor HTTP local: API JSON/NDJSON e ficheiros estáticos."""

import json
import mimetypes
import os
import socketserver
import sys
import urllib.parse
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from app import analysis, datasets

STATIC_DIR = Path(__file__).resolve().parent / "static"
HOST = "127.0.0.1"
PORT = int(os.environ.get("DNA_PORT") or 8765)


class Handler(BaseHTTPRequestHandler):
    server_version = "ProcDNA/1.0"

    def log_message(self, fmt, *args):
        sys.stderr.write("[%s] %s\n" % (self.log_date_time_string(), fmt % args))

    # --- respostas ---
    def _send(self, status, body, content_type):
        data = body if isinstance(body, bytes) else body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def _json(self, status, obj):
        self._send(status, json.dumps(obj, ensure_ascii=False), "application/json; charset=utf-8")

    def _error(self, status, message):
        self._json(status, {"error": message})

    def _body(self):
        length = int(self.headers.get("Content-Length", "0"))
        return json.loads(self.rfile.read(length) or b"{}")

    def _query(self):
        return urllib.parse.parse_qs(urllib.parse.urlsplit(self.path).query)

    def _param(self, query, key, default=""):
        return query.get(key, [default])[0]

    # --- rotas ---
    def do_GET(self):
        path = urllib.parse.urlsplit(self.path).path
        query = self._query()
        try:
            if path == "/api/datasets":
                self._json(HTTPStatus.OK, {"datasets": datasets.list_datasets()})
            elif path == "/api/analyze":
                self._stream_analysis(self._param(query, "dataset"))
            elif path == "/api/items":
                data = analysis.items(
                    self._param(query, "result"),
                    self._param(query, "type"),
                    self._param(query, "offset", "0"),
                    self._param(query, "limit", "25"),
                )
                self._json(HTTPStatus.OK, data)
            elif path == "/api/search":
                data = analysis.search(
                    self._param(query, "result"),
                    self._param(query, "q"),
                    self._param(query, "kind", "dna"),
                )
                self._json(HTTPStatus.OK, data)
            elif path == "/" or path == "/index.html":
                self._static("index.html")
            elif path.startswith("/static/"):
                self._static(path.removeprefix("/static/"))
            else:
                self._error(HTTPStatus.NOT_FOUND, "Página não encontrada.")
        except ValueError as error:
            self._error(HTTPStatus.BAD_REQUEST, str(error))
        except (BrokenPipeError, ConnectionResetError):
            pass

    def do_POST(self):
        path = urllib.parse.urlsplit(self.path).path
        if path != "/api/generate":
            self._error(HTTPStatus.NOT_FOUND, "Rota não encontrada.")
            return
        try:
            body = self._body()
            mode = body.get("mode")
            if mode == "random":
                name, log = datasets.generate_random(body.get("length", 6000))
            elif mode == "ncbi":
                name, log = datasets.fetch_ncbi(str(body.get("accession", "")))
            else:
                raise ValueError("Modo de geração desconhecido.")
            self._json(HTTPStatus.OK, {"dataset": name, "log": log})
        except ValueError as error:
            self._error(HTTPStatus.BAD_REQUEST, str(error))
        except Exception as error:
            self._error(HTTPStatus.INTERNAL_SERVER_ERROR, f"Erro ao gerar sequência: {error}")

    def _stream_analysis(self, name):
        if not name:
            self._error(HTTPStatus.BAD_REQUEST, "Falta o conjunto de dados.")
            return
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", "application/x-ndjson; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()

        def emit(kind, **payload):
            line = json.dumps({"type": kind, **payload}, ensure_ascii=False) + "\n"
            self.wfile.write(line.encode("utf-8"))
            self.wfile.flush()

        try:
            emit("log", text=f'A ler "DataSet/{name}"...')
            records, mtime = datasets.load_records(name)
            result = analysis.analyze(name, records, mtime, lambda text: emit("log", text=text))
            emit("done", payload=result["payload"])
        except ValueError as error:
            emit("error", text=str(error))
        except (BrokenPipeError, ConnectionResetError):
            pass
        except Exception as error:
            emit("error", text=f"Erro inesperado: {error}")

    def _static(self, relative):
        target = (STATIC_DIR / relative).resolve()
        if not target.is_relative_to(STATIC_DIR.resolve()) or not target.is_file():
            self._error(HTTPStatus.NOT_FOUND, "Ficheiro não encontrado.")
            return
        mime = mimetypes.guess_type(target.name)[0] or "application/octet-stream"
        if mime.startswith("text/") or mime == "application/javascript":
            mime += "; charset=utf-8"
        self._send(HTTPStatus.OK, target.read_bytes(), mime)


class Server(ThreadingHTTPServer):
    daemon_threads = True

    def server_bind(self):
        # Evita o DNS reverso de HTTPServer.server_bind, que pode bloquear.
        socketserver.TCPServer.server_bind(self)
        self.server_name = HOST
        self.server_port = self.server_address[1]


def main():
    server = Server((HOST, PORT), Handler)
    print(f"Aplicação web em http://{HOST}:{PORT}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServidor parado.")


if __name__ == "__main__":
    main()
