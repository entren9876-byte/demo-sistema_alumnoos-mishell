def listar_programas(supabase):
    return supabase.table("programa_estudios").select("*").order("id_programa").execute().data or []

def crear_programa(supabase, nombres):
    return supabase.table("programa_estudios").insert({"nombres": nombres}).execute().data

def listar_alumnos(supabase):
    respuesta = (
        supabase.table("alumno")
        .select("id_alumno,dni,nombres,apellidos,ciclo,telefono,direccion,id_programa,programa_estudios(nombres)")
        .order("id_alumno")
        .execute()
    )
    filas = respuesta.data or []
    for fila in filas:
        programa = fila.pop("programa_estudios", None)
        fila["programa"] = programa.get("nombres") if isinstance(programa, dict) else ""
    return filas

def crear_alumno(supabase, alumno):
    datos = alumno.to_dict() if hasattr(alumno, "to_dict") else alumno
    return supabase.table("alumno").insert(datos).execute().data

def listar_cursos(supabase):
    respuesta = (
        supabase.table("curso")
        .select("id_curso,nombre,ciclo,creditos,horas,id_programa,programa_estudios(nombres)")
        .order("id_curso")
        .execute()
    )
    filas = respuesta.data or []
    for fila in filas:
        programa = fila.pop("programa_estudios", None)
        fila["programa"] = programa.get("nombres") if isinstance(programa, dict) else ""
    return filas

def crear_curso(supabase, curso):
    datos = curso.to_dict() if hasattr(curso, "to_dict") else curso
    return supabase.table("curso").insert(datos).execute().data

def registrar_matricula(supabase, id_alumno, periodo):
    respuesta = supabase.rpc(
        "registrar_matricula_con_cursos",
        {"p_id_alumno": int(id_alumno), "p_periodo": periodo}
    ).execute()
    return respuesta.data

def listar_matriculas(supabase):
    respuesta = (
        supabase.table("matricula")
        .select("id_matricula,id_alumno,periodo,fecha_matricula,estado,alumno(nombres,apellidos,dni)")
        .order("id_matricula", desc=True)
        .execute()
    )
    filas = respuesta.data or []
    for fila in filas:
        alumno = fila.pop("alumno", None)
        if isinstance(alumno, dict):
            fila["alumno_nombre"] = f'{alumno.get("nombres", "")} {alumno.get("apellidos", "")}'.strip()
            fila["dni"] = alumno.get("dni", "")
        else:
            fila["alumno_nombre"] = ""
            fila["dni"] = ""
    return filas

def listar_cursos_asignados(supabase, id_matricula):
    respuesta = (
        supabase.table("detalle_matricula")
        .select("id_detalle,id_matricula,curso(id_curso,nombre,ciclo,creditos,horas)")
        .eq("id_matricula", int(id_matricula))
        .execute()
    )
    filas = []
    for item in (respuesta.data or []):
        curso = item.get("curso")
        if isinstance(curso, dict):
            filas.append(curso)
    return filas

def registrar_pago(supabase, id_matricula, monto, metodo, observacion):
    datos = {
        "id_matricula": int(id_matricula),
        "monto": float(monto),
        "metodo": metodo,
        "observacion": observacion
    }
    return supabase.table("pago").insert(datos).execute().data

def listar_pagos(supabase):
    respuesta = (
        supabase.table("pago")
        .select("id_pago,id_matricula,fecha_pago,monto,metodo,observacion")
        .order("id_pago", desc=True)
        .execute()
    )
    return respuesta.data or []
