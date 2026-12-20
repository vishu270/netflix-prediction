import streamlit as st
import pickle
import requests


# =================================================
# PAGE CONFIG
# =================================================

st.set_page_config(
    page_title="Netflix Movie Recommender",
    page_icon="🎬",
    layout="wide"
)


# =================================================
# LOAD DATA
# =================================================

movies = pickle.load(open("movie_list.pkl", "rb"))
similarity = pickle.load(open("similarity.pkl", "rb"))


# =================================================
# TMDB API KEY
# =================================================

API_KEY = st.secrets["TMDB_API_KEY"]


# =================================================
# FETCH POSTER FROM TMDB
# =================================================

def fetch_poster(movie_id):

    url = f"https://api.themoviedb.org/3/movie/{movie_id}"

    params = {
        "api_key": API_KEY,
        "language": "en-US"
    }

    try:

        response = requests.get(
            url,
            params=params,
            timeout=10
        )

        if response.status_code == 200:

            data = response.json()

            poster_path = data.get("poster_path")

            if poster_path:

                return (
                    "https://image.tmdb.org/t/p/w500"
                    + poster_path
                )

    except requests.exceptions.RequestException:

        return None

    return None


# =================================================
# RECOMMENDATION FUNCTION
# =================================================

def recommend(movie):

    # Find selected movie index
    index = movies[movies["title"] == movie].index[0]

    # Get similarity scores
    distances = similarity[index]

    # Sort movies by similarity
    movie_list = sorted(
        list(enumerate(distances)),
        reverse=True,
        key=lambda x: x[1]
    )[1:6]

    recommendations = []
    posters = []

    # Get 5 recommended movies
    for i in movie_list:

        movie_data = movies.iloc[i[0]]

        movie_name = movie_data["title"]

        movie_id = movie_data["movie_id"]

        # Fetch poster
        poster = fetch_poster(movie_id)

        recommendations.append(movie_name)
        posters.append(poster)

    return recommendations, posters


# =================================================
# TITLE
# =================================================

st.title("🎬 Netflix Movie Recommender")

st.write(
    "Select a movie and get 5 similar movie recommendations."
)


# =================================================
# MOVIE SELECTION
# =================================================

selected_movie = st.selectbox(
    "Select a movie",
    movies["title"].values
)


# =================================================
# RECOMMEND BUTTON
# =================================================

if st.button("🍿 Recommend"):

    recommendations, posters = recommend(selected_movie)

    st.subheader("Recommended Movies")

    # Create 5 columns
    columns = st.columns(5)

    # Display movies
    for col, movie, poster in zip(
        columns,
        recommendations,
        posters
    ):

        with col:

            # Show poster if available
            if poster:

                st.image(
                    poster,
                    use_container_width=True
                )

            else:

                st.info("Poster not available")

            # Show movie name
            st.write(
                f"**{movie}**"
            )