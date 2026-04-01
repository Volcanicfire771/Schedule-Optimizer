from flask import Flask, redirect, url_for, request, render_template
import json
from schedule_maker.scraper import getOutput
from schedule_maker.backtracking import placeCourse, filterCourses

app = Flask(__name__)

# with open("./schedule_maker/static/output.json", "r") as f:
#     data = json.load(f)

data = getOutput()

@app.route("/api/courses")
def get_courses():
    # print(data)
    return data

@app.route("/api/optimize/")
def get_schedules():
    selected_courses = request.args.getlist('courses')

    organized_courses = filterCourses(data, selected_courses)
    result = []
    placeCourse(0, [], organized_courses, selected_courses, result)
    print(result[0])
    for session in result[0]:
        session['start-time'] = int(session['start-time'])
        session['end-time'] = int(session['end-time'])
    return {"schedule":result}

@app.route("/", methods = ["GET","POST"])
def home():
    if request.method == "GET":
        return render_template("index.html")
    elif request.method == "POST":
        # print("psosign")
        data = request.get_json()
        courses = data["courses"]
        return redirect(url_for('get_schedules' , courses=courses))

    #Student will select these from front-end
    courses = [
    "ECE2103 - Data Structure & Algorithms ",
    "ECE2201 - Digital Logic Design ",
    "ECE2104 - Object-Oriented Programming ",
    "EBA2202 - Vector and Complex Analysis ",
    "ECE2401 - Discrete Mathematics ",
    "EEC2320 - Electronics I "
]

    # url = url_for('get_schedules', courses=courses)
    # return f"{url}"
