# Sistema de Alumnos

Aplicación con Streamlit y Supabase.

## Archivos
- app.py: interfaz Streamlit.
- servicios.py: consultas a Supabase.
- modelos.py: modelos Alumno y Curso.
- requirements.txt: dependencias.

## Configuración local
1. Instala Python.
2. Abre esta carpeta en Visual Studio Code.
3. En la terminal ejecuta: `py -m pip install -r requirements.txt`
4. Crea la carpeta `.streamlit` si no existe.
5. Copia `secrets.toml.example` como `secrets.toml`.
6. Coloca tu URL de Supabase y tu clave publishable en `secrets.toml`.
7. Ejecuta: `py -m streamlit run app.py`

## Inicio de sesión
Crea una cuenta autorizada en Supabase > Authentication > Users.
La aplicación requiere inicio de sesión; no habilites acceso anónimo a los datos de alumnos.

## GitHub y Streamlit Cloud
Sube `app.py`, `servicios.py`, `modelos.py`, `requirements.txt`, `.gitignore` y README.
No subas `.streamlit/secrets.toml`.
En Streamlit Cloud, agrega SUPABASE_URL y SUPABASE_KEY en App settings > Secrets.

## Importante
Este proyecto espera las tablas y columnas del SQL entregado:
programa_estudios(nombres), alumno(dni,nombres,apellidos,ciclo,telefono,direccion,id_programa),
curso(nombre,ciclo,creditos,horas,id_programa), matricula(id_alumno,periodo,fecha_matricula,estado),
detalle_matricula(id_matricula,id_curso), pago(id_matricula,monto,metodo,observacion).
La función RPC `registrar_matricula_con_cursos` debe estar creada.
Las políticas RLS deben permitir el acceso únicamente a cuentas autorizadas.
