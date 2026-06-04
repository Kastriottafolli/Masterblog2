import json
import os
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

POSTS_FILE = os.path.join(os.path.dirname(__file__), 'posts.json')


def load_posts():
    with open(POSTS_FILE, 'r') as f:
        return json.load(f)


def save_posts(posts):
    with open(POSTS_FILE, 'w') as f:
        json.dump(posts, f, indent=4)


def fetch_post_by_id(post_id):
    for post in load_posts():
        if post['id'] == post_id:
            return post
    return None


def generate_id(posts):
    if not posts:
        return 1
    return max(post['id'] for post in posts) + 1


@app.route('/')
def index():
    return render_template('index.html', posts=load_posts())


@app.route('/add', methods=['GET', 'POST'])
def add():
    if request.method == 'POST':
        posts = load_posts()
        new_post = {
            'id': generate_id(posts),
            'author': request.form.get('author', '').strip(),
            'title': request.form.get('title', '').strip(),
            'content': request.form.get('content', '').strip(),
            'likes': 0
        }
        posts.append(new_post)
        save_posts(posts)
        return redirect(url_for('index'))
    return render_template('add.html')


@app.route('/delete/<int:post_id>')
def delete(post_id):
    posts = [p for p in load_posts() if p['id'] != post_id]
    save_posts(posts)
    return redirect(url_for('index'))


@app.route('/update/<int:post_id>', methods=['GET', 'POST'])
def update(post_id):
    post = fetch_post_by_id(post_id)
    if post is None:
        return "Post not found", 404

    if request.method == 'POST':
        posts = load_posts()
        for p in posts:
            if p['id'] == post_id:
                p['author'] = request.form.get('author', '').strip()
                p['title'] = request.form.get('title', '').strip()
                p['content'] = request.form.get('content', '').strip()
                break
        save_posts(posts)
        return redirect(url_for('index'))

    return render_template('update.html', post=post)


@app.route('/like/<int:post_id>')
def like(post_id):
    posts = load_posts()
    for p in posts:
        if p['id'] == post_id:
            p['likes'] = p.get('likes', 0) + 1
            break
    save_posts(posts)
    return redirect(url_for('index'))


if __name__ == '__main__':
    app.run(host="0.0.0.0", port=5000, debug=True)
