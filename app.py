# app.py
# Interfaz de usuario por consola.

from inventario import Inventario
from producto import Producto


def leer_int(msg: str) -> int:
    while True:
        try:
            return int(input(msg).strip())
        except ValueError:
            print("[AVISO] Debe ingresar un número entero.")


def leer_float(msg: str) -> float:
    while True:
        try:
            return float(input(msg).strip().replace(",", "."))
        except ValueError:
            print("[AVISO] Debe ingresar un número (use . o ,).")


def leer_str(msg: str) -> str:
    while True:
        s = input(msg).strip()
        if s:
            return s
        print("[AVISO] No puede estar vacío.")


def mostrar_producto(p: Producto) -> None:
    print(f"ID: {p.id} | Nombre: {p.nombre} | Cantidad: {p.cantidad} | Precio: {p.precio:.2f}")


def menu() -> None:
    inv = Inventario()
    opciones = {
        "1": "Añadir producto",
        "2": "Eliminar producto por ID",
        "3": "Actualizar cantidad",
        "4": "Actualizar precio",
        "5": "Buscar por nombre",
        "6": "Mostrar todos",
        "0": "Salir",
    }
    while True:
        print("\n===== SISTEMA AVANZADO DE INVENTARIO =====")
        for k, v in opciones.items():
            print(f"{k}. {v}")
        op = input("Seleccione opción: ").strip()

        if op == "1":
            id_ = leer_int("ID: ")
            nombre = leer_str("Nombre: ")
            cantidad = leer_int("Cantidad: ")
            precio = leer_float("Precio: ")
            try:
                inv.anadir(Producto(id_, nombre, cantidad, precio))
                print("[OK] Producto añadido y guardado en archivo.")
            except Exception as e:
                print(f"[ERROR] {e}")

        elif op == "2":
            id_ = leer_int("ID a eliminar: ")
            try:
                inv.eliminar(id_)
                print("[OK] Producto eliminado y guardado en archivo.")
            except Exception as e:
                print(f"[ERROR] {e}")

        elif op == "3":
            id_ = leer_int("ID a actualizar cantidad: ")
            cantidad = leer_int("Nueva cantidad: ")
            try:
                inv.actualizar_cantidad(id_, cantidad)
                print("[OK] Cantidad actualizada en archivo.")
            except Exception as e:
                print(f"[ERROR] {e}")

        elif op == "4":
            id_ = leer_int("ID a actualizar precio: ")
            precio = leer_float("Nuevo precio: ")
            try:
                inv.actualizar_precio(id_, precio)
                print("[OK] Precio actualizado en archivo.")
            except Exception as e:
                print(f"[ERROR] {e}")

        elif op == "5":
            nombre = leer_str("Nombre a buscar: ")
            resultados = inv.buscar_por_nombre(nombre)
            if not resultados:
                print("[INFO] No se encontraron productos con ese nombre.")
            else:
                for p in resultados:
                    mostrar_producto(p)

        elif op == "6":
            items = inv.mostrar_todos()
            if not items:
                print("[INFO] Inventario vacío.")
            else:
                for (id_, nombre, cant, precio) in items:
                    print(f"ID: {id_} | Nombre: {nombre} | Cantidad: {cant} | Precio: {precio:.2f}")

        elif op == "0":
            print("Saliendo...")
            break
        else:
            print("[AVISO] Opción inválida.")


if __name__ == "__main__":
    menu()