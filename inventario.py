# inventario.py
# Clase Inventario que integra colecciones (dict, list, set, tuple) y persistencia en archivos JSONL.

import json
import os
from typing import Dict, List, Optional, Set, Tuple
from datetime import datetime
from producto import Producto

INVENTARIO_FILENAME = "inventario.txt"  # Formato JSON Lines (una línea por producto)


def _ts() -> str:
    return datetime.now().strftime("%Y%m%d_%H%M%S")


class Inventario:
    """
    Estructura principal del sistema.
    - Usa un diccionario para acceso O(1) por ID.
    - Mantiene un set con nombres en minúsculas para búsquedas rápidas por nombre.
    - Mantiene una lista de tuplas (log) para auditar operaciones.
    - Persiste en archivo JSONL con escritura atómica.
    """

    def __init__(self, ruta_archivo: str = INVENTARIO_FILENAME) -> None:
        self.ruta_archivo = ruta_archivo
        self._items: Dict[int, Producto] = {}  # Diccionario: id -> Producto
        self._nombres: Set[str] = set()  # Conjunto de nombres (minúsculas) para búsqueda
        self._log: List[Tuple[str, int, str]] = []  # Lista de tuplas (accion, id, timestamp)
        self._cargar()

    # ---------------- Persistencia ---------------- #
    def _cargar(self) -> None:
        """Recupera el inventario desde archivo JSONL. Si no existe, lo crea vacío."""
        try:
            with open(self.ruta_archivo, "r", encoding="utf-8") as f:
                lineas = f.readlines()
        except FileNotFoundError:
            # Crear archivo vacío
            with open(self.ruta_archivo, "w", encoding="utf-8") as f:
                f.write("")
            return
        except PermissionError:
            raise PermissionError("Permiso denegado al leer el archivo de inventario.")

        try:
            for linea in lineas:
                linea = linea.strip()
                if not linea:
                    continue
                data = json.loads(linea)
                p = Producto.from_dict(data)
                self._items[p.id] = p
                self._nombres.add(p.nombre.lower())
        except (json.JSONDecodeError, ValueError) as e:
            # Si está corrupto, respaldar y reiniciar
            respaldo = f"{self.ruta_archivo}.bak_{_ts()}"
            try:
                os.replace(self.ruta_archivo, respaldo)
                self._log.append(("respaldado_por_corrupcion", -1, _ts()))
            except OSError:
                # Si no se pudo respaldar, lanzar para que el usuario sepa
                raise
            with open(self.ruta_archivo, "w", encoding="utf-8") as f:
                f.write("")
            self._items.clear()
            self._nombres.clear()

    def _guardar(self) -> None:
        """Escritura atómica usando archivo temporal y replace."""
        tmp = self.ruta_archivo + ".tmp"
        try:
            with open(tmp, "w", encoding="utf-8") as f:
                for p in self._items.values():
                    f.write(json.dumps(p.to_dict(), ensure_ascii=False) + "\n")
            os.replace(tmp, self.ruta_archivo)
        except PermissionError:
            # Limpieza del temporal si existe y no hay permisos
            try:
                if os.path.exists(tmp):
                    os.remove(tmp)
            except OSError:
                pass
            raise
        except OSError as e:
            try:
                if os.path.exists(tmp):
                    os.remove(tmp)
            except OSError:
                pass
            raise OSError(f"Fallo al guardar el archivo de inventario: {e}")

    # ---------------- Operaciones CRUD ---------------- #
    def anadir(self, producto: Producto) -> None:
        """Añade un producto al inventario. Registra en log y persiste."""
        if producto.id in self._items:
            raise ValueError(f"Ya existe un producto con ID {producto.id}")
        self._items[producto.id] = producto
        self._nombres.add(producto.nombre.lower())
        try:
            self._guardar()
        finally:
            self._log.append(("anadir", producto.id, _ts()))

    def eliminar(self, id_: int) -> None:
        """Elimina un producto por ID y actualiza colecciones auxiliares."""
        if id_ not in self._items:
            raise KeyError(f"No existe un producto con ID {id_}")
        prod = self._items.pop(id_)
        # Si no queda otro producto con el mismo nombre, quitar del set
        if not any(p.nombre.lower() == prod.nombre.lower() for p in self._items.values()):
            self._nombres.discard(prod.nombre.lower())
        try:
            self._guardar()
        finally:
            self._log.append(("eliminar", id_, _ts()))

    def actualizar_cantidad(self, id_: int, nueva_cantidad: int) -> None:
        if id_ not in self._items:
            raise KeyError(f"No existe un producto con ID {id_}")
        self._items[id_].cantidad = nueva_cantidad
        try:
            self._guardar()
        finally:
            self._log.append(("actualizar_cantidad", id_, _ts()))

    def actualizar_precio(self, id_: int, nuevo_precio: float) -> None:
        if id_ not in self._items:
            raise KeyError(f"No existe un producto con ID {id_}")
        self._items[id_].precio = nuevo_precio
        try:
            self._guardar()
        finally:
            self._log.append(("actualizar_precio", id_, _ts()))

    # ---------------- Búsquedas / Listados ---------------- #
    def buscar_por_nombre(self, nombre: str) -> List[Producto]:
        """Devuelve lista de productos cuyo nombre coincide (case-insensitive)."""
        n = nombre.strip().lower()
        if n not in self._nombres:
            return []
        return [p for p in self._items.values() if p.nombre.lower() == n]

    def obtener(self, id_: int) -> Optional[Producto]:
        """Obtiene un producto por ID o None si no existe."""
        return self._items.get(id_)

    def mostrar_todos(self) -> List[Tuple[int, str, int, float]]:
        """Devuelve un listado inmutable (tuplas) para vista segura."""
        return [(p.id, p.nombre, p.cantidad, p.precio) for p in self._items.values()]

    # ---------------- Utilidades ---------------- #
    def log_operaciones(self) -> List[Tuple[str, int, str]]:
        """Devuelve el log (lista de tuplas inmutables)."""
        return list(self._log)