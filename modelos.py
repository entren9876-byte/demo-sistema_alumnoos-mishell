from dataclasses import dataclass, asdict

@dataclass
class Alumno:
    dni: str
    nombres: str
    apellidos: str
    ciclo: str
    telefono: str
    direccion: str
    id_programa: int

    def to_dict(self):
        return asdict(self)

@dataclass
class Curso:
    nombre: str
    ciclo: str
    creditos: int
    horas: int
    id_programa: int

    def to_dict(self):
        return asdict(self)
