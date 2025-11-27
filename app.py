from flask import Flask, request, jsonify, render_template
import pandas as pd
from scipy.sparse import csr_matrix
from sklearn.neighbors import NearestNeighbors
import difflib
import os

app = Flask(__name__)

print("=" * 50)
print("Starting Movie Recommender...")
print("=" * 50)

movies = pd.read_csv("movies.csv")
ratings = pd.read_csv("ratings.csv")
links = pd.read_csv("links.csv")

print(f"Loaded {len(movies)} movies")

movie_user_matrix = ratings.pivot(index='movieId', columns='userId', values='rating').fillna(0)
movie_user_matrix_sparse = csr_matrix(movie_user_matrix.values)
model_knn = NearestNeighbors(metric='cosine', algorithm='brute', n_neighbors=20)
model_knn.fit(movie_user_matrix_sparse)
print("Model ready!")

def get_poster_url(movie_id):
    try:
        link_row = links[links['movieId'] == movie_id]
        if not link_row.empty:
            imdb_id = str(link_row.iloc[0]['imdbId']).zfill(7)
            return f"https://img.omdbapi.com/?i=tt{imdb_id}&apikey=trilogy"
    except:
        pass
    
    movie_name = movies[movies['movieId'] == movie_id].iloc[0]['title'].replace(' ', '+')
    colors = ['FF6B6B', '4ECDC4', '45B7D1', 'FFA07A', '98D8C8', 'F7DC6F']
    color = colors[movie_id % len(colors)]
    return f"https://via.placeholder.com/300x450/{color}/ffffff?text={movie_name}"

def get_movie_id(title):
    exact_match = movies[movies['title'].str.contains(title, case=False, regex=False, na=False)]
    if not exact_match.empty:
        return exact_match.iloc[0]['movieId']
    
    all_titles = movies['title'].tolist()
    close_matches = difflib.get_close_matches(title, all_titles, n=1, cutoff=0.4)
    if close_matches:
        return movies[movies['title'] == close_matches[0]].iloc[0]['movieId']
    return None

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/recommend', methods=['POST'])
def recommend():
    try:
        data = request.get_json()
        movie_title = data.get('movie_name', '').strip()
        
        if not movie_title:
            return jsonify({'error': 'Please enter a movie name'}), 400

        movie_id = get_movie_id(movie_title)
        
        if movie_id is None:
            return jsonify({'error': f'Movie not found. Try another!'}), 404
        
        if movie_id not in movie_user_matrix.index:
            return jsonify({'error': 'Not enough ratings for this movie.'}), 400

        query_index = movie_user_matrix.index.get_loc(movie_id)
        distances, indices = model_knn.kneighbors(
            movie_user_matrix.iloc[query_index, :].values.reshape(1, -1), 
            n_neighbors=7
        )

        recommendations = []
        for i in range(1, len(distances.flatten())):
            idx = indices.flatten()[i]
            rec_movie_id = movie_user_matrix.index[idx]
            movie_row = movies[movies['movieId'] == rec_movie_id].iloc[0]
            
            recommendations.append({
                'title': movie_row['title'],
                'genres': movie_row['genres'].replace('|', ', '),
                'poster': get_poster_url(rec_movie_id)
            })

        found_title = movies[movies['movieId'] == movie_id].iloc[0]['title']
        print(f"Success! Found: {found_title}")
        
        return jsonify({
            'movie_found': found_title,
            'recommendations': recommendations
        }), 200
        
    except Exception as e:
        print(f"Error: {e}")
        return jsonify({'error': 'Server error'}), 500

if __name__ == '__main__':
    app.run(debug=True)
