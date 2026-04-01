import json

# # Check if the a single item conflicts with any item in the schedule
# def isSafe(item, curr_schedule):
#     for i in curr_schedule:
#         if(conflictChecker(item,i)):
#             return False
#     return True

def filterCourses(all_courses, course_names):
    new_courses = {}
    for department in all_courses:
        for name in course_names:
            new_courses[name] = all_courses[department][name]

    return new_courses

# Check if two items have a conflic
def conflictChecker(item1, item2):

    if(item1["Day"] == item2["Day"]):
        if(item1["start-time"] < item2["end-time"] and item2["start-time"] < item1["end-time"]):
            return True
    
    return False

def isGroupSafe(group_slots, curr_schedule):
    for new_slot in group_slots:
        for existing_slot in curr_schedule:
            if conflictChecker(new_slot, existing_slot):
                return False
    return True

def placeCourse(courseidx, schedule, organized_courses, subject_ordering, result):

    
    if(courseidx == len(subject_ordering)):
        result.append(list(schedule)) 
        return
    

    course_name = subject_ordering[courseidx]
    course_groups = organized_courses[course_name]


    for gp_id, slots in course_groups.items():

        if(isGroupSafe(slots, schedule)):
            schedule.extend(slots)

            placeCourse(courseidx+1, schedule, organized_courses, subject_ordering, result)

            
            for i in range(len(slots)):
                schedule.pop()








class Weekly_Schedule(object):
    

    def __init__(self, schedule):
        self.schedule = schedule
        self.gaps = 0
        self.days_on = 0
        self.score = 0
        self.calculate_metrics()
        self.calculate_score()

    def calculate_score(self):
        self.score = (self.days_on*10) + self.gaps

    def calculate_metrics(self):
        day_map = {}

        for item in self.schedule:
            day = item["Day"]

            if day not in day_map:
                day_map[day] = []
            
            day_map[day].append(item)
        
        self.days_on = len(day_map)

        total_gaps = 0
        for day, slots in day_map.items():
            # Sort slots by start-time so we can check the distance between them
            slots.sort(key=lambda x: x["start-time"])
            
            for i in range(len(slots) - 1):
                current_end = slots[i]["end-time"]
                next_start = slots[i+1]["start-time"]
                
                # A gap exists if there is empty space between end of one and start of next
                # If slot 2 ends at 2 and slot 3 starts at 4, that's a 2-slot gap.
                if next_start > current_end:
                    total_gaps += (next_start - current_end)
        
        self.gaps = total_gaps-1





def export_to_html(schedule_obj, filename="my_schedule.html"):
    days = ["Saturday", "Sunday", "Monday", "Tuesday", "Wednesday", "Thursday"]
    max_slots = 12  # AASTMT often goes up to slot 10 or 12

    # Create a 2D grid for the table: {Day: {Slot: SlotData}}
    timetable = {day: {} for day in days}
    for item in schedule_obj.schedule:
        day = item["Day"]
        start = item["start-time"]
        
        # Handling potential missing end-time
        end = item.get("end-time", start)
        
        # Mark all slots occupied by this class
        for slot in range(start, end + 1):
            timetable[day][slot] = item

    # Use DOUBLE braces {{ }} for CSS so .format() ignores them
    html_template = """
    <html>
    <head>
        <meta charset="UTF-8">
        <style>
            body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background-color: #f9f9f9; padding: 20px; }}
            h2 {{ color: #2c3e50; text-align: center; }}
            .metrics {{ background: #fff; padding: 10px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); margin-bottom: 20px; text-align: center; }}
            table {{ border-collapse: collapse; width: 100%; background: #fff; box-shadow: 0 4px 6px rgba(0,0,0,0.1); }}
            th, td {{ border: 1px solid #dfe6e9; padding: 12px; text-align: center; height: 60px; }}
            th {{ background-color: #34495e; color: white; text-transform: uppercase; font-size: 0.9em; }}
            .day-label {{ background-color: #ecf0f1; font-weight: bold; width: 100px; }}
            .class-cell {{ background-color: #e3f2fd; border-left: 4px solid #1976d2; }}
            .course-name {{ font-weight: bold; color: #2c3e50; display: block; }}
            .type {{ font-size: 0.85em; color: #1976d2; font-weight: bold; }}
            .instructor {{ font-size: 0.8em; color: #636e72; font-style: italic; display: block; margin-top: 4px; }}
            .group {{ font-size: 0.75em; color: #b2bec3; }}
        </style>
    </head>
    <body>
        <h2>AASTMT Schedule Proposal</h2>
        <div class="metrics">
            <strong>Days on Campus:</strong> {days_on} | 
            <strong>Total Gaps:</strong> {gaps} Slots | 
            <strong>Score:</strong> {score:.2f}
        </div>
        <table>
            <tr>
                <th>Day / Slot</th>
                {header_slots}
            </tr>
            {table_rows}
        </table>
    </body>
    </html>
    """

    # Generate the header slots dynamically
    header_slots = "".join([f"<th>Slot {i}</th>" for i in range(1, max_slots + 1)])

    # Generate the rows
    table_rows = ""
    for day in days:
        table_rows += f"<tr><td class='day-label'>{day}</td>"
        for slot in range(1, max_slots + 1):
            if slot in timetable[day]:
                item = timetable[day][slot]
                # Only display the full text on the FIRST slot of a multi-slot class
                if slot == item["start-time"]:
                    table_rows += f"""
                    <td class="class-cell">
                        <span class="course-name">{item['Course']}</span>
                        <span class="type">{item['Type']}</span>
                        <span class="instructor">{item['instructor']}</span>
                        <span class="group">Group: {item['Group']}</span>
                    </td>"""
                else:
                    # For following slots of the same class, just color the cell
                    table_rows += '<td class="class-cell"></td>'
            else:
                table_rows += "<td></td>"
        table_rows += "</tr>"

    # Final formatting
    final_html = html_template.format(
        days_on=schedule_obj.days_on, 
        gaps=schedule_obj.gaps, 
        score=schedule_obj.score,
        header_slots=header_slots,
        table_rows=table_rows
    )
    
    with open(filename, "w", encoding="utf-8") as f:
        f.write(final_html)
    
    print(f"Successfully exported to {filename}")



if __name__ == '__main__':

    course_names = []
    organized_courses = {}

    with open("/home/margh/Projects/flask_app/schedule_maker/static/output.json", "r") as f:
        organized_courses = json.load(f)

    with open("/home/margh/Projects/flask_app/schedule_maker/static/course_names.json", "r") as f:
        course_names = json.load(f)

    # print(course_names)
    # print(organized_courses)

    result = []
    placeCourse(0, [], organized_courses, course_names, result)

    print(len(result))

    arr_schedule = []
    for i in result:
        schedule = Weekly_Schedule(i)
        arr_schedule.append(schedule)

        # Sort by score (ascending, since lower score = better)
    arr_schedule.sort(key=lambda x: x.score)
    # Export the top 3 options to see the difference
    for i in range(min(3, len(arr_schedule))):
        export_to_html(arr_schedule[i], f"best_option_{i+1}.html")
