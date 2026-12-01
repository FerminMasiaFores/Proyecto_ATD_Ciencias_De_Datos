# Recibe los datos de una película obtenidos de Yelmo y los adapta
# al formato común de CineData. Comprueba que tenga identificador
# y título, y organiza el resto de la información para poder
# almacenarla posteriormente en la base de datos.
def normalizar_pelicula_yelmo(pelicula):

    id_pelicula = pelicula.get("id") or ""
    titulo = pelicula.get("name") or ""

    # Si falta la información básica,
    # no podemos identificar la película.
    if not id_pelicula or not titulo:
        return None

    return {
        "cadena": "Yelmo",
        "id_externo": id_pelicula,
        "titulo": titulo,
        "titulo_original": pelicula.get("originalName") or "",
        "generos": pelicula.get("genre") or [],
        "duracion": pelicula.get("length") or "",
        "sinopsis": pelicula.get("synopsis") or "",
        "clasificacion": pelicula.get("rating") or "",
        "fecha_estreno": (
            pelicula.get("releaseDate") or ""
        )[:10]
    }

# Recorre todas las películas descargadas de Yelmo y utiliza
# normalizar_pelicula_yelmo() para convertirlas al formato común.
# Descarta las que no tengan los datos mínimos necesarios
# y devuelve una lista con las películas normalizadas.
def normalizar_peliculas_yelmo(peliculas):

    resultado = []

    for pelicula in peliculas:

        normalizada = normalizar_pelicula_yelmo(
            pelicula
        )

        if normalizada is not None:
            resultado.append(normalizada)

    return resultado