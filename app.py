from flask import Flask, render_template, request
from granite_helper import ask_granite

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/get_plan', methods=['POST'])
def get_plan():
    goal = request.form.get('goal')
    duration = request.form.get('duration')
    extra = request.form.get('extra')

    # Build optimized prompt
    prompt = f"""
Goal: {goal}
Additional Info: {extra}
"""

    # Call Granite with goal and duration
    granite_response = ask_granite(prompt, duration)


    return render_template('result.html', plan=granite_response, goal=goal, duration=duration)

if __name__ == '__main__':
    app.run(debug=True)
