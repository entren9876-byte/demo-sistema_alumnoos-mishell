
# =====================================================
# CERTIFICADOS SSL PARA STREAMLIT CLOUD
# Deben configurarse antes de importar Supabase.
# =====================================================
import os
import certifi

os.environ["SSL_CERT_FILE"] = certifi.where()
os.environ["REQUESTS_CA_BUNDLE"] = certifi.where()
os.environ["CURL_CA_BUNDLE"] = certifi.where()

# =====================================================
# IMPORTACIONES
# =====================================================
import streamlit as st
import pandas as pd
from supabase import create_client

from servicios import (
    listar_programas,
    crear_programa,
    listar_alumnos,
    crear_alumno,
    listar_cursos,
    crear_curso,
    registrar_matricula,
    listar_matriculas,
    listar_cursos_asignados,
    registrar_pago,
    listar_pagos,
)

from modelos import Alumno, Curso


# =====================================================
# CONFIGURACIÓN DE LA PÁGINA
# =====================================================
st.set_page_config(
    page_title="Sistema de Gestión de Alumnos",
    page_icon="🎓",
    layout="wide",
)

st.markdown(
    """
    <style>
        .stApp {
            background-color: #faf8ff;
        }

        [data-testid="stSidebar"] {
            background-color: #eee8ff;
        }

        h1, h2, h3 {
            color: #57358c;
        }

        div.stButton > button {
            background-color: #7046a6;
            color: white;
            border-radius: 8px;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("🎓 Sistema de Gestión de Alumnos")
st.caption(
    "Administración de programas, alumnos, cursos, matrículas y pagos"
)


# =====================================================
# CONEXIÓN CON SUPABASE
# =====================================================
@st.cache_resource
def conectar_supabase():
    url = st.secrets["SUPABASE_URL"]
    clave = st.secrets["SUPABASE_KEY"]

    return create_client(url, clave)


try:
    supabase = conectar_supabase()

except Exception as error:
    st.error("No se pudo conectar con Supabase.")

    st.write(
        "Revisa la configuración de Secrets en Streamlit Cloud."
    )

    st.caption(f"Detalle del error: {error}")

    st.stop()


# =====================================================
# MENÚ PRINCIPAL SIN CONTRASEÑA
# =====================================================
with st.sidebar:
    st.title("🎓 MENÚ PRINCIPAL")
    st.success("Acceso directo")

    pagina = st.radio(
        "Selecciona una sección:",
        [
            "Inicio",
            "Programas",
            "Alumnos",
            "Cursos",
            "Matrículas",
            "Cursos asignados",
            "Pagos",
        ],
    )


# =====================================================
# FUNCIONES AUXILIARES
# =====================================================
def mostrar_error(error):
    st.error(f"Ocurrió un error: {error}")

    if "permission denied" in str(error).lower():
        st.warning(
            "Supabase está rechazando la operación por permisos. "
            "No habilites acceso público a los datos personales."
        )


def mostrar_tabla(datos, mensaje="No hay registros para mostrar."):
    if datos:
        st.dataframe(
            pd.DataFrame(datos),
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.info(mensaje)


# =====================================================
# SECCIÓN INICIO
# =====================================================
try:

    if pagina == "Inicio":

        st.subheader("Panel principal")

        programas = listar_programas(supabase)
        alumnos = listar_alumnos(supabase)
        cursos = listar_cursos(supabase)
        matriculas = listar_matriculas(supabase)

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Programas", len(programas))
        col2.metric("Alumnos", len(alumnos))
        col3.metric("Cursos", len(cursos))
        col4.metric("Matrículas", len(matriculas))

        st.markdown("### Bienvenido")

        st.write(
            "Desde este sistema puedes administrar los programas "
            "de estudio, alumnos, cursos, matrículas y pagos."
        )


    # =================================================
    # SECCIÓN PROGRAMAS
    # =================================================
    elif pagina == "Programas":

        st.subheader("Programas de estudio")

        programas = listar_programas(supabase)

        mostrar_tabla(programas)

        with st.form("form_programa"):

            nombre = st.text_input("Nombre del programa")

            guardar = st.form_submit_button("Registrar programa")

        if guardar:

            if nombre.strip():

                try:
                    crear_programa(supabase, nombre.strip())

                    st.success("Programa registrado correctamente.")

                    st.rerun()

                except Exception as error:
                    mostrar_error(error)

            else:
                st.warning("Escribe el nombre del programa.")


    # =================================================
    # SECCIÓN ALUMNOS
    # =================================================
    elif pagina == "Alumnos":

        st.subheader("Registro de alumnos")

        programas = listar_programas(supabase)

        st.markdown("### Alumnos registrados")

        mostrar_tabla(listar_alumnos(supabase))

        if not programas:

            st.warning(
                "Primero debes registrar un programa de estudio."
            )

        else:

            opciones_programas = {
                programa["nombres"]: programa["id_programa"]
                for programa in programas
            }

            st.markdown("### Registrar nuevo alumno")

            with st.form("form_alumno"):

                dni = st.text_input(
                    "DNI",
                    max_chars=8,
                )

                nombres = st.text_input("Nombres")

                apellidos = st.text_input("Apellidos")

                ciclo = st.selectbox(
                    "Ciclo",
                    ["I", "II", "III", "IV", "V", "VI"],
                )

                telefono = st.text_input("Teléfono")

                direccion = st.text_input("Dirección")

                programa_nombre = st.selectbox(
                    "Programa de estudios",
                    list(opciones_programas.keys()),
                )

                guardar = st.form_submit_button("Registrar alumno")

            if guardar:

                if not (dni.isdigit() and len(dni) == 8):

                    st.warning("El DNI debe tener 8 números.")

                elif not nombres.strip() or not apellidos.strip():

                    st.warning("Completa los nombres y apellidos.")

                else:

                    try:

                        alumno = Alumno(
                            dni=dni,
                            nombres=nombres.strip(),
                            apellidos=apellidos.strip(),
                            ciclo=ciclo,
                            telefono=telefono.strip(),
                            direccion=direccion.strip(),
                            id_programa=opciones_programas[programa_nombre],
                        )

                        crear_alumno(supabase, alumno)

                        st.success("Alumno registrado correctamente.")

                        st.rerun()

                    except Exception as error:
                        mostrar_error(error)


    # =================================================
    # SECCIÓN CURSOS
    # =================================================
    elif pagina == "Cursos":

        st.subheader("Administración de cursos")

        programas = listar_programas(supabase)

        mostrar_tabla(listar_cursos(supabase))

        if not programas:

            st.warning("Primero registra un programa.")

        else:

            opciones_programas = {
                programa["nombres"]: programa["id_programa"]
                for programa in programas
            }

            with st.form("form_curso"):

                nombre = st.text_input("Nombre del curso")

                ciclo = st.selectbox(
                    "Ciclo",
                    ["I", "II", "III", "IV", "V", "VI"],
                )

                creditos = st.number_input(
                    "Créditos",
                    min_value=1,
                    max_value=20,
                    value=3,
                )

                horas = st.number_input(
                    "Horas",
                    min_value=1,
                    max_value=40,
                    value=4,
                )

                programa_nombre = st.selectbox(
                    "Programa",
                    list(opciones_programas.keys()),
                )

                guardar = st.form_submit_button("Registrar curso")

            if guardar:

                if nombre.strip():

                    try:

                        curso = Curso(
                            nombre=nombre.strip(),
                            ciclo=ciclo,
                            creditos=int(creditos),
                            horas=int(horas),
                            id_programa=opciones_programas[programa_nombre],
                        )

                        crear_curso(supabase, curso)

                        st.success("Curso registrado correctamente.")

                        st.rerun()

                    except Exception as error:
                        mostrar_error(error)

                else:
                    st.warning("Escribe el nombre del curso.")


    # =================================================
    # SECCIÓN MATRÍCULAS
    # =================================================
    elif pagina == "Matrículas":

        st.subheader("Registro de matrículas")

        alumnos = listar_alumnos(supabase)

        if not alumnos:

            st.info("Primero registra un alumno.")

        else:

            opciones_alumnos = {
                (
                    f'{alumno["dni"]} - '
                    f'{alumno["nombres"]} '
                    f'{alumno["apellidos"]} '
                    f'(Ciclo {alumno["ciclo"]})'
                ): alumno["id_alumno"]
                for alumno in alumnos
            }

            with st.form("form_matricula"):

                alumno_texto = st.selectbox(
                    "Selecciona al alumno",
                    list(opciones_alumnos.keys()),
                )

                periodo = st.text_input(
                    "Periodo académico",
                    value="2026-II",
                )

                guardar = st.form_submit_button(
                    "Matricular y asignar cursos"
                )

            if guardar:

                if not periodo.strip():

                    st.warning("Escribe el periodo académico.")

                else:

                    try:

                        resultado = registrar_matricula(
                            supabase,
                            opciones_alumnos[alumno_texto],
                            periodo.strip(),
                        )

                        st.success(
                            "Matrícula registrada y cursos asignados."
                        )

                        st.json(resultado)

                    except Exception as error:
                        mostrar_error(error)

        st.markdown("### Matrículas registradas")

        mostrar_tabla(listar_matriculas(supabase))


    # =================================================
    # SECCIÓN CURSOS ASIGNADOS
    # =================================================
    elif pagina == "Cursos asignados":

        st.subheader("Cursos asignados por matrícula")

        matriculas = listar_matriculas(supabase)

        if not matriculas:

            st.info("Todavía no existen matrículas.")

        else:

            opciones_matriculas = {
                (
                    f'Matrícula {matricula["id_matricula"]} - '
                    f'{matricula.get("alumno_nombre", "Alumno")} - '
                    f'{matricula["periodo"]}'
                ): matricula["id_matricula"]
                for matricula in matriculas
            }

            seleccion = st.selectbox(
                "Selecciona una matrícula",
                list(opciones_matriculas.keys()),
            )

            cursos_asignados = listar_cursos_asignados(
                supabase,
                opciones_matriculas[seleccion],
            )

            mostrar_tabla(cursos_asignados)


    # =================================================
    # SECCIÓN PAGOS
    # =================================================
    elif pagina == "Pagos":

        st.subheader("Registro de pagos")

        matriculas = listar_matriculas(supabase)

        if not matriculas:

            st.info(
                "Primero registra una matrícula para ingresar un pago."
            )

        else:

            opciones_matriculas = {
                (
                    f'Matrícula {matricula["id_matricula"]} - '
                    f'{matricula.get("alumno_nombre", "Alumno")} - '
                    f'{matricula["periodo"]}'
                ): matricula["id_matricula"]
                for matricula in matriculas
            }

            with st.form("form_pago"):

                matricula_texto = st.selectbox(
                    "Selecciona la matrícula",
                    list(opciones_matriculas.keys()),
                )

                monto = st.number_input(
                    "Monto (S/)",
                    min_value=0.01,
                    value=100.00,
                    step=10.00,
                )

                metodo = st.selectbox(
                    "Método de pago",
                    [
                        "Efectivo",
                        "Transferencia",
                        "Tarjeta",
                        "Yape/Plin",
                    ],
                )

                observacion = st.text_input("Observación")

                guardar = st.form_submit_button("Registrar pago")

            if guardar:

                try:

                    registrar_pago(
                        supabase,
                        opciones_matriculas[matricula_texto],
                        monto,
                        metodo,
                        observacion,
                    )

                    st.success("Pago registrado correctamente.")

                    st.rerun()

                except Exception as error:
                    mostrar_error(error)

        st.markdown("### Pagos registrados")

        mostrar_tabla(listar_pagos(supabase))


except Exception as error:

    mostrar_error(error)

