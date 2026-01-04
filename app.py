from flask import Flask, render_template, url_for, request, redirect
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
# This tells Flask to create a database file inside your folder
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///todo.db'
db = SQLAlchemy(app)

# This defines what your To-Do task looks like in the database
class Todo(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.String(200), nullable=False)
    completed = db.Column(db.Integer, default=0) #tells if completed or not completed
    stars = db.Column(db.Integer, default=0) # NEW COLUMN
    

# This is the main page logic
@app.route('/', methods=['POST', 'GET'])
def index():
    if request.method == 'POST':
        task_content = request.form['content']
        # New tasks start with 0 stars and 0 (To Do) status
        new_task = Todo(content=task_content, completed=0, stars=0)

        try:
            db.session.add(new_task)
            db.session.commit()
            return redirect('/')
        except:
            return 'There was an issue adding your task'

    else:
        # 1. Fetch all tasks
        tasks = Todo.query.all()
        
        # 2. Calculate Dashboard Stats
        total = len(tasks)
        progress = Todo.query.filter_by(completed=1).count()
        done = Todo.query.filter_by(completed=2).count()
        
        # 3. Calculate Total Stars Collected
        # This sums the 'stars' column for every task in the list
        total_stars = sum(task.stars for task in tasks)
        
        # 4. Calculate Success Percentage
        percent = 0
        if total > 0:
            percent = round((done / total) * 100)
        
        # 5. Send everything to the HTML template
        return render_template('index.html', 
                               tasks=tasks, 
                               total=total, 
                               progress=progress, 
                               done=done, 
                               percent=percent,
                               total_stars=total_stars)
    
@app.route('/delete/<int:id>')
def delete(id):
    task_to_delete = Todo.query.get_or_404(id)

    try:
        db.session.delete(task_to_delete)
        db.session.commit()
        return redirect('/')
    except:
        return 'There was a problem deleting that task'

@app.route('/update/<int:id>', methods=['POST'])
def update(id):
    task = Todo.query.get_or_404(id)
    action = request.form.get('action') # This grabs what was selected in the dropdown

    if action == 'delete':
        db.session.delete(task)
    elif action == 'complete':
        if task.completed != 2:
            task.stars = 5
        task.completed = 2
    elif action == 'incomplete' or action == 'incomplete':
        task.stars = 0
        task.completed = 1   if action == 'in progress' else 0
    
    db.session.commit()
    return redirect('/')

# This is the 'Gear' that starts the engine
if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)