from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os

app = Flask(__name__)

# --- Configuration ---
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///blog.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'Thanathip' # ใช้ Secret Key เดิมของคุณ
app.config['UPLOAD_FOLDER'] = 'static/uploads' # โฟลเดอร์สำหรับเก็บไฟล์อัปโหลด

# ตรวจสอบว่ามีโฟลเดอร์ uploads หรือไม่ ถ้าไม่มีให้สร้างขึ้นมา
if not os.path.exists(app.config['UPLOAD_FOLDER']):
    os.makedirs(app.config['UPLOAD_FOLDER'])

db = SQLAlchemy(app)

# --- Database Models ---
class Post(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
   
    def __repr__(self):
        return f'<Post {self.title}>'

# สร้างฐานข้อมูล
with app.app_context():
    db.create_all()

# --- Routes ---

@app.route('/')
def home():
    return render_template('hello.html')

@app.route('/about')
def about():
    return render_template('about.html')

# --- ระบบ Contact ---
@app.route('/contact', methods=['GET', 'POST'])
def show_contact():
    if request.method == 'POST':
        name = request.form.get('name')
        # เพิ่ม Flash Message เพื่อแจ้งเตือนว่าส่งข้อความสำเร็จ
        flash(f'ขอบคุณคุณ {name} ที่ส่งข้อความหาเรา! ✨', 'success')
        return redirect(url_for('show_contact'))
    return render_template('contact.html')

# --- ระบบ Blog ---
@app.route('/blog')
def blog():
    posts = Post.query.order_by(Post.created_at.desc()).all()
    return render_template('blog.html', posts=posts)

@app.route('/create-post', methods=['POST'])
def create_post():
    new_post = Post(
        title=request.form['title'],
        content=request.form['content']
    )
    db.session.add(new_post)
    db.session.commit()
    flash('สร้างโพสต์ใหม่เรียบร้อยแล้ว!', 'success')
    return redirect(url_for('blog'))

@app.route('/delete-post/<int:id>', methods=['POST'])
def delete_post(id):
    post = Post.query.get_or_404(id)
    db.session.delete(post)
    db.session.commit()
    flash('ลบโพสต์เรียบร้อยแล้ว', 'info')
    return redirect(url_for('blog'))

# --- ระบบ Login (จำลอง) ---
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        if username: # ตรวจสอบว่าใส่ชื่อมาหรือไม่
            session['user'] = username
            flash(f'ยินดีต้อนรับคุณ {username}!', 'success')
            return redirect(url_for('home'))
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('user', None)
    flash('ออกจากระบบเรียบร้อยแล้ว', 'info')
    return redirect(url_for('home'))

# --- ระบบ Upload ---
@app.route('/upload', methods=['GET', 'POST'])
def upload_file():
    if request.method == 'POST':
        if 'file' not in request.files:
            flash('ไม่มีไฟล์ถูกเลือก', 'danger')
            return redirect(request.url)
        file = request.files['file']
        if file.filename == '':
            flash('ชื่อไฟล์ว่างเปล่า', 'danger')
            return redirect(request.url)
        if file:
            filename = file.filename
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            flash('อัปโหลดไฟล์สำเร็จ! ✨', 'success')
            return redirect(url_for('upload_file'))
    return render_template('upload.html')

# --- Custom Error Pages ---
@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404

@app.errorhandler(403)
def forbidden(e):
    return render_template('403.html'), 403

@app.errorhandler(500)
def internal_server_error(e):
    return render_template('500.html'), 500

# --- API (JSON) ---
@app.route('/api/posts')
def api_posts():
    posts = Post.query.all()
    return jsonify([
        {
            'id': p.id,
            'title': p.title,
            'content': p.content,
            'created_at': p.created_at.strftime('%Y-%m-%d %H:%M:%S')
        }
        for p in posts
    ])

if __name__ == '__main__':
    app.run(debug=True)