# Pokédorable

Aplicación web desarrollada con Python y Flask para consultar una selección de Pokémon, buscar y filtrar la Pokédex, ver fichas detalladas y realizar batallas por turnos contra un rival controlado por el servidor.

**Autora:** Cristina Fernández  
**Módulo:** Desarrollo Web en Entorno Servidor (DWES)  
**Curso:** 2026/27

## Funcionalidades

- Página de bienvenida con un formulario para introducir el nombre del entrenador.
- Validación del nombre: entre 3 y 15 caracteres.
- Listado de Pokémon con búsqueda por nombre y filtro por tipo.
- Ficha individual con imágenes, altura, peso, tipos, estadísticas y ataques.
- Selección de un Pokémon y de un rival distinto elegido aleatoriamente.
- Selección aleatoria de cuatro ataques para cada participante.
- Sistema de combate por turnos contra un rival controlado por el servidor.
- Cálculo de daño, precisión, golpes críticos y ventajas de tipos.
- Visualización de los puntos de salud restantes de ambos Pokémon.
- Historial completo de la batalla.
- Control de ataques no válidos y de batallas finalizadas.
- Posibilidad de iniciar una nueva batalla contra otro rival o volver a la Pokédex.
- Sesión para conservar el entrenador, el Pokémon elegido y el estado de la batalla durante la navegación.
- Cierre de sesión mediante una petición POST.

## Tecnologías

- Python 3
- Flask
- Flask-Session
- Flask-WTF y WTForms
- Jinja2
- HTML5 y CSS3
- JSON

## Estructura del proyecto

```text
Pokedorable/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── forms/
│   │   └── entrenador_form.py
│   ├── models/
│   │   ├── pokemon.py
│   │   ├── movimiento.py
│   │   └── battle.py
│   ├── repositories/
│   │   └── pokemon_repository.py
│   ├── routes/
│   │   ├── decorators.py
│   │   ├── main_routes.py
│   │   └── battle_routes.py
│   ├── services/
│   │   └── pokemon_service.py
│   ├── templates/
│   │   ├── base.html
│   │   ├── index.html
│   │   ├── pokemons.html
│   │   ├── pokemon.html
│   │   └── batalla.html
│   └── static/
│       ├── css/
│       │   └── estilos.css
│       └── img/
│           ├── pokeball.png
│           ├── superball.png
│           ├── ultraball.png
│           └── masterball.png
├── data/
│   └── pokemons-cute.json
├── .gitignore
├── requirements.txt
└── README.md
```

El entorno virtual (`venv/`) y los archivos temporales de sesión no se incluyen en la entrega.

## Arquitectura por capas

El proyecto separa las responsabilidades para que las rutas no tengan que leer directamente el JSON ni concentrar toda la lógica:

- **Presentación — `app/routes/` y `app/templates/`:** las rutas reciben las peticiones, llaman a los servicios, gestionan la sesión y seleccionan la plantilla que se devuelve. Las plantillas Jinja muestran los datos.
- **Negocio — `app/services/pokemon_service.py`:** busca Pokémon, aplica los filtros por nombre y tipo, selecciona rivales y ataques aleatorios, prepara las traducciones necesarias para las vistas y se encarga de crear las batallas.
- **Persistencia — `app/repositories/pokemon_repository.py`:** lee el fichero JSON y construye los objetos `Pokemon`. El acceso al fichero queda aislado en el repositorio.
- **Dominio — `app/models/`:** contiene los modelos que representan los Pokémon, sus movimientos y las batallas. `Pokemon` incluye métodos para calcular su clasificación de peso, el total de estadísticas y los puntos de salud máximos. `Move` representa cada movimiento y `Battle` contiene la lógica del combate.
- **Formularios — `app/forms/`:** `EntrenadorForm` define el formulario de entrada mediante Flask-WTF, con validadores y protección CSRF integrada en el formulario.

El flujo habitual es **ruta → servicio → repositorio → modelo**. Los datos obtenidos regresan a través de las capas hasta llegar a la ruta, que selecciona la plantilla correspondiente.

En la batalla, la ruta llama a la función `crear_batalla()` del servicio para preparar los participantes y crear el objeto `Battle`. Después utiliza los métodos del modelo para ejecutar los ataques y consultar el estado del combate.

De esta forma, la preparación de la batalla se realiza en el servicio y las reglas del combate se mantienen en el modelo, evitando concentrar esta lógica en las rutas o en las plantillas.

El repositorio no renderiza plantillas y el servicio no depende de Flask ni gestiona peticiones HTTP. Si en el futuro cambiase el formato de los datos, el punto principal que habría que adaptar sería el repositorio.

El JSON se carga una vez cuando se importa el repositorio. Los ataques del JSON se convierten en objetos `Move` y se guardan en cada Pokémon.

Para iniciar una batalla, el servicio crea copias de los Pokémon seleccionados, evitando modificar los objetos originales del repositorio al asignarles los cuatro ataques aleatorios.

Solo `app/` contiene `__init__.py`; las subcarpetas se importan como paquetes de espacio de nombres de Python 3. La ruta del archivo JSON se calcula a partir de la ubicación del propio módulo, por lo que no depende del directorio actual de la terminal.

## Blueprints y organización de las rutas

Se utilizan dos Blueprints, registrados en `app/main.py`:

- **`main_bp` — `app/routes/main_routes.py`:** contiene la página de inicio (`/`) y el cierre de sesión (`/logout`). Son las rutas relacionadas con la entrada y la sesión general del entrenador.
- **`battle_bp` — `app/routes/battle_routes.py`:** contiene el listado (`/pokemons`), el detalle (`/pokemons/<int:id>/`), la batalla (`/battle`) y la creación de una nueva batalla (`/battle/new`). Estas rutas forman el flujo de consulta, selección y combate de Pokémon.

Esta separación mantiene juntas las rutas que cumplen funciones relacionadas y satisface el requisito de disponer, como mínimo, de dos Blueprints.

Para construir las URL internas se utiliza `url_for`, incluyendo el nombre del Blueprint en el endpoint. Por ejemplo, `battle.listado_pokemons`.

## Formularios con Flask-WTF

El proyecto incorpora la carpeta `forms/`, donde se encuentra la clase `EntrenadorForm`.

Esta clase hereda de `FlaskForm` y utiliza validadores para comprobar que el nombre del entrenador no esté vacío y tenga entre 3 y 15 caracteres.

La plantilla de inicio utiliza los campos del formulario y `form.hidden_tag()` para incluir el campo de protección CSRF correspondiente.

## Instalación y ejecución

Se necesita Python 3 y Git.

1. Clona el repositorio y entra en su carpeta:

   ```bash
   git clone https://github.com/CristinaFR8/Pokedorable.git
   cd Pokedorable
   ```

2. Crea y activa un entorno virtual.

   En Windows PowerShell:

   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

   En Git Bash:

   ```bash
   python -m venv venv
   source venv/Scripts/activate
   ```

3. Instala las dependencias:

   ```bash
   python -m pip install -r requirements.txt
   ```

4. Arranca la aplicación desde la carpeta raíz del proyecto:

   ```bash
   python -m app.main
   ```

5. Abre [http://127.0.0.1:5038/](http://127.0.0.1:5038/) en el navegador.

Se utiliza `python -m app.main` porque el proyecto está organizado como un paquete y usa imports absolutos como `app.routes...`.

La aplicación dispone de una clave secreta de desarrollo predeterminada para facilitar las pruebas locales. Para un despliegue real debe configurarse `SECRET_KEY` mediante una variable de entorno y no utilizar una clave pública o conocida.

## Vistas y flujo de interacción

### Inicio — `/`

Muestra la bienvenida y dos Pokémon de ejemplo. El formulario envía el campo `trainer` mediante POST.

`EntrenadorForm`, definido como una clase de Flask-WTF, comprueba que el campo no esté vacío y que tenga entre 3 y 15 caracteres. La plantilla incluye `form.hidden_tag()` para enviar el token CSRF.

Si los datos son válidos, el nombre se guarda en la sesión y se redirige a la Pokédex.

### Listado — `/pokemons`

Requiere que haya un entrenador válido en la sesión. Permite buscar Pokémon por nombre y filtrarlos por tipo.

Estos filtros se envían mediante parámetros de URL porque describen la búsqueda actual y resulta útil poder recargarla o compartirla.

Otro formulario permite elegir un Pokémon por su nombre. Si existe, su identificador se guarda en la sesión, se elimina la batalla anterior si existe y se redirige a la pantalla de combate.

### Detalle — `/pokemons/<id>/`

Muestra los datos del Pokémon indicado por su identificador: imágenes, altura, peso, clasificación calculada por `Pokemon`, tipos, estadísticas gráficas y ataques.

Si no existe ese identificador, la ruta devuelve una respuesta 404. Se necesita una sesión de entrenador para acceder.

### Batalla — `/battle`

Recupera de la sesión el Pokémon seleccionado. Si todavía no existe una batalla, la ruta llama a la función `crear_batalla()` del servicio.

Esta función selecciona un rival aleatorio distinto del Pokémon del entrenador, crea copias de ambos Pokémon y asigna cuatro ataques aleatorios a cada participante.

El servicio devuelve un objeto `Battle` y la ruta guarda su representación como diccionario en la sesión.

La pantalla muestra los dos Pokémon, sus nombres, imágenes, puntos de salud, los cuatro ataques del entrenador y el historial de la batalla.

Cuando el entrenador pulsa un botón de ataque, se envía una petición POST con el nombre original del movimiento. El modelo comprueba que el ataque sea válido y que la batalla no haya terminado.

Primero ataca el Pokémon del entrenador y, si el rival sigue teniendo puntos de salud, la CPU responde con uno de sus cuatro ataques elegido aleatoriamente.

Después de ejecutar los ataques, se actualiza la batalla en la sesión y se redirige a `/battle` mediante una petición GET. Esto evita que se repita el ataque al recargar la página.

Cuando uno de los Pokémon llega a cero puntos de salud, se muestra el resultado de la batalla y desaparecen los botones de ataque.

### Nueva batalla — `/battle/new`

Esta ruta recibe una petición POST y comprueba que la batalla anterior haya terminado.

Se conserva el identificador del rival anterior y se elimina la batalla de la sesión. Al volver a `/battle`, el servicio crea una nueva batalla con el mismo Pokémon del entrenador y un rival distinto del anterior.

Los puntos de salud se recuperan, el historial comienza vacío y se seleccionan de nuevo los cuatro ataques de cada participante.

También existe la opción de volver a la Pokédex para seleccionar otro Pokémon.

### Cierre de sesión — `/logout`

El botón aparece cuando hay un entrenador en la sesión. Envía una petición POST que elimina los datos de sesión mediante `session.clear()` y vuelve a la página principal.

## Gestión de sesión

Se utiliza Flask-Session con almacenamiento en archivos (`SESSION_TYPE = "filesystem"`) y sesiones no permanentes.

- `session["trainer"]`: nombre del entrenador. Se conserva para identificar al usuario durante la navegación y proteger las vistas que requieren haber pasado por el inicio.
- `session["pokemon"]`: identificador del Pokémon seleccionado, necesario para recuperar la elección sin pasarla por la URL.
- `session["battle"]`: diccionario que contiene los participantes, sus Pokémon y ataques, el historial de turnos y el ganador de la batalla.
- `session["rival_anterior"]`: identificador del rival de la batalla anterior. Se utiliza temporalmente para evitar que se repita el mismo rival al iniciar una nueva batalla.

La clase `Battle` dispone de los métodos `to_dict()` y `from_dict()` para convertir el objeto en un diccionario y reconstruirlo cuando se recibe una nueva petición.

De esta forma, se guardan datos serializables en la sesión en lugar de guardar directamente los objetos del modelo.

Las rutas del Blueprint de batalla están protegidas mediante el decorador `require_entrenador`, que comprueba que exista un entrenador en la sesión.

Los filtros no se guardan en la sesión: se envían por parámetros de URL y pueden modificarse desde la propia dirección.

Al cerrar sesión, `session.clear()` elimina los datos anteriores.

## Fase V: lógica de combate

### Modelo de batalla

La clase `Battle`, definida en `app/models/battle.py`, representa una batalla entre dos participantes.

La estructura de la batalla contiene:

- `participants`: lista con los dos participantes. El índice 0 corresponde al entrenador y el índice 1 a la CPU.
- `turns`: lista con todos los ataques realizados durante la batalla.
- `winner`: índice del participante ganador. Su valor es `None` mientras la batalla no haya terminado.

Cada turno contiene los siguientes datos:

| Clave | Descripción |
|---|---|
| `number` | Número consecutivo del turno, comenzando en 1. |
| `attacker` | Índice del participante que realiza el ataque. |
| `move` | Nombre del movimiento utilizado. |
| `hit` | Indica si el ataque ha acertado. |
| `damage` | Cantidad de daño calculada para el ataque. |
| `remaining_hp` | Puntos de salud restantes del defensor. |
| `critical` | Indica si se ha producido un golpe crítico. |
| `effective` | Indica si el ataque tiene ventaja de tipo. |

Las claves `critical` y `effective` se han añadido para implementar las mecánicas avanzadas sin modificar las claves obligatorias del enunciado.

### Métodos principales

| Método | Función |
|---|---|
| `attack(move_name)` | Ejecuta el ataque del entrenador y la respuesta de la CPU si el rival sigue teniendo puntos de salud. |
| `current_hp(participant)` | Calcula los puntos de salud actuales del participante a partir de su vida máxima y del daño recibido. |
| `is_over()` | Comprueba si la batalla ha terminado. |
| `log()` | Devuelve una lista de mensajes que describen lo ocurrido en cada turno. |
| `to_dict()` | Convierte la batalla en un diccionario para guardarla en la sesión. |
| `from_dict(data)` | Reconstruye un objeto `Battle` a partir de los datos guardados. |

### Lógica básica

El entrenador siempre ataca primero. Si el rival sigue teniendo puntos de salud después del ataque, responde con un movimiento aleatorio.

Para determinar si un ataque acierta, se utiliza la precisión del movimiento. Se genera un número aleatorio entre 1 y 100 y se compara con su precisión. Si la precisión es `None`, el movimiento siempre acierta.

Cuando un ataque acierta, el daño básico se calcula utilizando un porcentaje aleatorio entre el 15 % y el 30 % de los puntos de salud máximos del defensor. El resultado se convierte en un número entero.

Si el ataque falla, el daño es cero.

Los puntos de salud nunca pueden ser inferiores a cero. Cuando uno de los participantes llega a cero, se registra el ganador y termina la batalla.

### Mecánicas avanzadas

Se han añadido dos mecánicas inspiradas en los juegos de Pokémon para que las batallas sean más variadas.

#### Golpes críticos

Cada ataque que acierta tiene un 10 % de probabilidad de convertirse en un golpe crítico.

Cuando se produce un crítico, el daño se multiplica por 1,5 y se registra en el turno mediante la clave `critical`.

Esta mecánica se ha elegido para introducir un elemento de azar adicional y hacer que un mismo movimiento pueda causar diferentes cantidades de daño.

#### Ventajas de tipos

Se utiliza un diccionario que relaciona los tipos de los movimientos con los tipos de Pokémon frente a los que tienen ventaja.

Por ejemplo:

- Fuego tiene ventaja frente a Planta, Hielo, Bicho y Acero.
- Agua tiene ventaja frente a Fuego, Tierra y Roca.
- Eléctrico tiene ventaja frente a Agua y Volador.

Si el tipo del movimiento tiene ventaja frente a alguno de los tipos del defensor, el daño se multiplica por 1,5 y se registra mediante la clave `effective`.

Esta mecánica se ha elegido para que el daño no dependa únicamente del azar, sino también de la relación entre el tipo del movimiento y los tipos del Pokémon defensor.

Si un ataque es crítico y supereficaz al mismo tiempo, se aplican ambos multiplicadores. El daño se convierte en un número entero después de aplicar cada multiplicador.

Para simplificar el combate, no se han implementado resistencias, inmunidades ni multiplicadores adicionales cuando el defensor tiene dos tipos.

Tampoco se utiliza la potencia del movimiento para calcular el daño. Se ha mantenido el cálculo básico propuesto en el enunciado y todos los movimientos se tratan como ataques normales, incluidos los movimientos de estado. La potencia se muestra únicamente como información del movimiento.

El objetivo no es reproducir todas las reglas de los juegos originales, sino implementar un sistema de combate sencillo que combine el azar y las características de los movimientos.

### Historial de batalla

Cada ataque queda registrado en la lista `turns`.

El método `log()` genera mensajes en lenguaje natural indicando el Pokémon atacante, el movimiento utilizado, si ha acertado y el daño causado.

También informa cuando se produce un golpe crítico o un ataque supereficaz.

El servicio prepara las traducciones de los movimientos mediante la función `obtener_historial_batalla()` para mostrar el historial en castellano, mientras que los nombres originales se mantienen en el modelo.

### Control de excepciones

Se han creado dos excepciones personalizadas:

- `InvalidMove`: se lanza cuando el movimiento recibido no pertenece a los cuatro ataques del Pokémon del entrenador.
- `BattleOver`: se lanza cuando se intenta realizar un ataque después de que la batalla haya terminado.

La ruta captura estas excepciones y muestra un mensaje al usuario sin modificar el estado de la batalla existente.

### Comprobaciones realizadas

Durante el desarrollo se han realizado pruebas manuales para comprobar:

- Victoria del entrenador y de la CPU.
- Actualización de los puntos de salud.
- Ataques acertados y fallidos.
- Aparición de golpes críticos y ataques supereficaces.
- Registro de los ataques en el historial.
- Finalización de la batalla cuando un Pokémon llega a cero puntos de salud.
- Creación de una nueva batalla contra otro rival.
- Conservación del estado al recargar la página.
- Rechazo de movimientos no válidos.
- Rechazo de peticiones de ataque después de finalizar la batalla.

## Datos y plantillas

Los datos están en `data/pokemons-cute.json`. El repositorio lo lee una vez al importarse y crea objetos `Pokemon` y `Move` a partir de sus campos.

Las plantillas utilizan herencia Jinja: `base.html` contiene la estructura compartida, la navegación y el pie de página; las demás plantillas rellenan sus bloques.

Las rutas y los recursos estáticos se generan con `url_for`.