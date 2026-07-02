#!/usr/bin/env python3
"""TCP proxy: port 8093 -> 8094"""
import socket, select, sys, signal

def forward(src, dst):
    try:
        while True:
            r, _, _ = select.select([src, dst], [], [], 1.0)
            if src in r:
                data = src.recv(65536)
                if not data: break
                dst.sendall(data)
            if dst in r:
                data = dst.recv(65536)
                if not data: break
                src.sendall(data)
    except:
        pass
    finally:
        try: src.close()
        except: pass
        try: dst.close()
        except: pass

def main():
    signal.signal(signal.SIGINT, lambda s, f: sys.exit(0))
    signal.signal(signal.SIGTERM, lambda s, f: sys.exit(0))
    
    proxy = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    proxy.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    # Don't use SO_REUSEPORT - we want exclusive ownership
    
    try:
        proxy.bind(('0.0.0.0', 8093))
    except OSError as e:
        print(f"ERROR: Cannot bind to 8093: {e}")
        sys.exit(1)
    
    proxy.listen(50)
    proxy.settimeout(2.0)
    print(f"Proxy running: 0.0.0.0:8093 -> 127.0.0.1:8094")
    sys.stdout.flush()
    
    while True:
        try:
            conn, addr = proxy.accept()
            backend = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            try:
                backend.connect(('127.0.0.1', 8094))
                forward(conn, backend)
            except:
                conn.close()
                backend.close()
        except socket.timeout:
            continue
        except:
            break

if __name__ == '__main__':
    main()
