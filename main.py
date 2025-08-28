from flask import Flask, request, render_template_string
import random

app = Flask(__name__)

html_page = """
    <!doctype html>
    <html>
      <head>
        <title>Workout & Meal Schedule</title>
        <style>
          body { font-family: Arial, sans-serif; margin: 40px; background: #f7f7f7; }
          .section { background: white; padding: 20px; margin-top: 20px; border-radius: 10px; box-shadow: 0 2px 5px rgba(0,0,0,0.1); }
          table { width: 100%; border-collapse: collapse; margin-top: 10px; }
          th, td { border: 1px solid #ccc; padding: 10px; text-align: left; }
          th { background-color: #eee; }
        </style>
      </head>
      <body>
        <h2>📋 กรอกข้อมูลของคุณเพื่อรับตารางออกกำลังกายและแผนอาหาร</h2>
        <form method="post">
          <label>ชื่อ:</label><br>
          <input type="text" name="name" required><br><br>

          <label>เพศ:</label><br>
          <select name="gender" required>
            <option value="" disabled selected>-- เลือกเพศ --</option>
            <option value="male">ชาย</option>
            <option value="female">หญิง</option>
          </select><br><br>

          <label>อายุ (ปี):</label><br>
          <input type="number" name="age" required><br><br>

          <label>น้ำหนัก (kg):</label><br>
          <input type="number" step="0.1" name="weight" required><br><br>

          <label>ส่วนสูง (cm):</label><br>
          <input type="number" step="0.1" name="height" required><br><br>

          <label>น้ำหนักที่ต้องการลด (kg):</label><br>
          <input type="number" step="0.1" name="target_weight" required><br><br>

          <input type="submit" value="ดูตาราง">
        </form>

        {% if workout_schedule %}
        <div class="section">
          <h3>👤 ข้อมูลของคุณ</h3>
          <p><strong>ชื่อ:</strong> {{ name }}</p>
          <p><strong>เพศ:</strong> {{ gender_label }}</p>
          <p><strong>อายุ:</strong> {{ age }} ปี</p>
          <p><strong>น้ำหนัก:</strong> {{ weight }} kg</p>
          <p><strong>ส่วนสูง:</strong> {{ height }} cm</p>
          <p><strong>น้ำหนักที่ต้องการลด:</strong> {{ target_weight }} kg</p>
          <p><strong>📊 ดัชนีมวลกาย (BMI):</strong> {{ "%.1f"|format(bmi) }} - {{ bmi_category }}</p>
          <p><strong>🔥 แคลอรี่ที่ควรได้รับต่อวัน:</strong> {{ daily_calories }} kcal</p>
        </div>

        {% if age|int > 45 %}
        <div class="section">
          <h3>💡 คำแนะนำพิเศษสำหรับคุณ</h3>
          <p style="background-color: #e8f5e8; padding: 15px; border-radius: 5px; border-left: 4px solid #28a745;">
            <strong>ในวัยนี้ ไม่จำเป็นต้องออกกำลังกายหักโหม ควรมุ่งไปที่การดูแลสุขภาพ เพียงแค่ขยับตัวให้เยอะๆในหนึ่งวัน และเลือกทานอาหารที่มีประโยชน์ เพียงแค่นี้ก็เพียงพอ</strong>
          </p>
        </div>
        {% else %}
        <div class="section">
          {{ workout_schedule | safe }}
        </div>
        {% endif %}

        <div class="section">
          {{ meal_plan | safe }}
        </div>
        {% endif %}
      </body>
    </html>
    """

def calculate_bmi(weight, height):
    weight = float(weight)
    height = float(height) / 100  # แปลง cm เป็น m
    bmi = weight / (height ** 2)
    
    if bmi < 18.5:
        return bmi, "น้ำหนักน้อย"
    elif 18.5 <= bmi < 25:
        return bmi, "น้ำหนักปกติ"
    elif 25 <= bmi < 30:
        return bmi, "น้ำหนักเกิน"
    else:
        return bmi, "อ้วน"

def generate_workout_schedule(age, weight, height, gender):
        age = int(age)
        bmi, bmi_category = calculate_bmi(weight, height)

        # แบ่งตามช่วงอายุ
        if 1 <= age <= 12:
            age_group = "เด็ก"
        elif 13 <= age <= 25:
            age_group = "วัยรุ่น"
        elif 26 <= age <= 45:
            age_group = "ผู้ใหญ่"
        else:
            age_group = "ผู้สูงอายุ"

        # กำหนดความหนักของการออกกำลังกายตาม BMI
        if bmi_category == "น้ำหนักน้อย":
            intensity = "เบา"
        elif bmi_category == "น้ำหนักปกติ":
            intensity = "ปานกลาง"
        else:  # น้ำหนักเกิน หรือ อ้วน
            intensity = "หนัก"

        workouts = {
            "เด็ก": {
                "เบา": ["วิ่งเล่นในสวน 15 นาที", "เดินเล่นกับครอบครัว", "ว่ายน้ำ 20 นาที", "เล่นกีฬาเบา ๆ"],
                "ปานกลาง": ["วิ่งเล่นในสวน 25 นาที", "เดินเล่นกับครอบครัว", "ว่ายน้ำ 30 นาที", "เล่นกีฬาเบา ๆ", "ปั่นจักรยาน"],
                "หนัก": ["วิ่งเล่นในสวน 30 นาที", "เดินเร็วกับครอบครัว", "ว่ายน้ำ 40 นาที", "เล่นฟุตบอล", "ปั่นจักรยาน 30 นาที"]
            },
            "วัยรุ่น": {
                "male": {
                    "เบา": {
                        "จันทร์": "เวทเทรนนิ่งเบา: bicep curls 8 ครั้ง × 2 เซต",
                        "อังคาร": "คาร์ดิโอเบา: เดินเร็ว 20 นาที",
                        "พุธ": "เวทเทรนนิ่งเบา: Push ups 5 ครั้ง × 2 เซต",
                        "พฤหัสบดี": "คาร์ดิโอเบา: ปั่นจักรยาน 15 นาที",
                        "ศุกร์": "เวทเทรนนิ่งเบา: Squats 8 ครั้ง × 2 เซต",
                        "เสาร์": "เดินเร็ว 25 นาที",
                        "อาทิตย์": "พัก"
                    },
                    "ปานกลาง": {
                        "จันทร์": "เวทเทรนนิ่ง: bicep curls 12 ครั้ง × 3 เซต",
                        "อังคาร": "คาร์ดิโอ: วิ่ง 25 นาที",
                        "พุธ": "เวทเทรนนิ่ง: Push ups / Squats 12 ครั้ง × 3 เซต",
                        "พฤหัสบดี": "คาร์ดิโอ: HIIT 20 นาที",
                        "ศุกร์": "เวทเทรนนิ่ง: Deadlifts / Lunges",
                        "เสาร์": "เดินเร็ว 30 นาที",
                        "อาทิตย์": "พัก"
                    },
                    "หนัก": {
                        "จันทร์": "เวทเทรนนิ่งหนัก: bicep curls 15 ครั้ง × 4 เซต + คาร์ดิโอ 10 นาที",
                        "อังคาร": "คาร์ดิโอหนัก: วิ่ง 35 นาที + กระโดดเชือก 10 นาที",
                        "พุธ": "เวทเทรนนิ่งหนัก: Push ups / Squats 15 ครั้ง × 4 เซต",
                        "พฤหัสบดี": "คาร์ดิโอหนัก: HIIT 30 นาที",
                        "ศุกร์": "เวทเทรนนิ่งหนัก: Deadlifts / Lunges 15 ครั้ง × 4 เซต",
                        "เสาร์": "คาร์ดิโอ: วิ่ง 40 นาที",
                        "อาทิตย์": "เดินช้า ๆ 30 นาที"
                    }
                },
                "female": {
                    "เบา": {
                        "จันทร์": "เวทเทรนนิ่งเบา: Arm curls 8 ครั้ง × 2 เซต",
                        "อังคาร": "คาร์ดิโอเบา: เต้นแอโรบิก 15 นาที",
                        "พุธ": "เวทเทรนนิ่งเบา: Plank 20 วินาที × 2 เซต",
                        "พฤหัสบดี": "คาร์ดิโอเบา: เดินเร็ว 20 นาที",
                        "ศุกร์": "เวทเทรนนิ่งเบา: Squats 8 ครั้ง × 2 เซต",
                        "เสาร์": "โยคะ 20 นาที",
                        "อาทิตย์": "พัก"
                    },
                    "ปานกลาง": {
                        "จันทร์": "เวทเทรนนิ่ง: Arm curls / Squats 12 ครั้ง × 3 เซต",
                        "อังคาร": "คาร์ดิโอ: เต้นแอโรบิก 25 นาที",
                        "พุธ": "เวทเทรนนิ่ง: Plank 45 วินาที / Lunges 12 ครั้ง × 3 เซต",
                        "พฤหัสบดี": "คาร์ดิโอ: Zumba 25 นาที",
                        "ศุกร์": "เวทเทรนนิ่ง: Russian twists / Wall sits",
                        "เสาร์": "โยคะ 30 นาที",
                        "อาทิตย์": "พัก"
                    },
                    "หนัก": {
                        "จันทร์": "เวทเทรนนิ่งหนัก: Arm curls / Squats 15 ครั้ง × 4 เซต + คาร์ดิโอ 10 นาที",
                        "อังคาร": "คาร์ดิโอหนัก: เต้นแอโรบิก 35 นาที + กระโดดเชือก 10 นาที",
                        "พุธ": "เวทเทรนนิ่งหนัก: Plank 60 วินาที / Lunges 15 ครั้ง × 4 เซต",
                        "พฤหัสบดี": "คาร์ดิโอหนัก: HIIT 30 นาที",
                        "ศุกร์": "เวทเทรนนิ่งหนัก: Russian twists / Wall sits 15 ครั้ง × 4 เซต",
                        "เสาร์": "คาร์ดิโอ: วิ่ง 35 นาที",
                        "อาทิตย์": "เดินช้า ๆ 25 นาที"
                    }
                }
            },
            "ผู้ใหญ่": {
                "male": {
                    "เบา": ["เดิน 20 นาที", "ปั่นจักรยานเบา 15 นาที", "ว่ายน้ำเบา 20 นาที", "ยืดกล้ามเนื้อ 15 นาที"],
                    "ปานกลาง": ["เดินเร็ว 25 นาที", "ปั่นจักรยาน 20 นาที", "ว่ายน้ำ 30 นาที", "Squats 12 ครั้ง × 2 เซต"],
                    "หนัก": ["เดินเร็ว 35 นาที", "ปั่นจักรยาน 30 นาที", "ว่ายน้ำ 40 นาที", "Squats 15 ครั้ง × 3 เซต + Push ups 10 ครั้ง × 3 เซต"]
                },
                "female": {
                    "เบา": ["เดิน 20 นาที", "เต้นแอโรบิกเบา 15 นาที", "โยคะ 20 นาที", "ยืดกล้ามเนื้อ 15 นาที"],
                    "ปานกลาง": ["เดินเร็ว 25 นาที", "เต้นแอโรบิก 20 นาที", "โยคะ 25 นาที", "Squats 12 ครั้ง × 2 เซต"],
                    "หนัก": ["เดินเร็ว 35 นาที", "เต้นแอโรบิก 30 นาที", "โยคะ 30 นาที", "Squats 15 ครั้ง × 3 เซต + Lunges 12 ครั้ง × 3 เซต"]
                }
            }
        }

        schedule = f"<h3>📅 ตารางออกกำลังกาย 7 วัน สำหรับ{age_group}"
        if age_group != "เด็ก":
            schedule += f"{'ชาย' if gender == 'male' else 'หญิง'}"
        schedule += f" (อายุ {age} ปี, BMI: {bmi:.1f} - {bmi_category}, ระดับ: {intensity})</h3>"
        
        schedule += """
        <table>
          <tr>
            <th>วัน</th>
            <th>ช่วงเย็น</th>
          </tr>
        """

        days = ["จันทร์", "อังคาร", "พุธ", "พฤหัสบดี", "ศุกร์", "เสาร์", "อาทิตย์"]

        for i, day in enumerate(days):
            if age_group == "เด็ก":
                activity = random.choice(workouts["เด็ก"][intensity])
            elif age_group == "วัยรุ่น":
                if day in workouts["วัยรุ่น"][gender][intensity]:
                    activity = workouts["วัยรุ่น"][gender][intensity][day]
                else:
                    activity = "พัก"
            elif age_group == "ผู้ใหญ่":
                if i == 6:  # วันอาทิตย์
                    activity = "พัก หรือ เดินช้า ๆ 20 นาที"
                else:
                    activity = random.choice(workouts["ผู้ใหญ่"][gender][intensity])
            else:
                activity = "พัก"

            schedule += f"""
            <tr>
              <td>{day}</td>
              <td>{activity}</td>
            </tr>
            """

        schedule += "</table>"
        return schedule, age_group, bmi, bmi_category

def calculate_daily_calories(age, weight, height, gender, target_weight):
    age = int(age)
    weight = float(weight)
    height = float(height)
    target_weight = float(target_weight)
    
    # คำนวณ BMR (Basal Metabolic Rate) ด้วยสูตร Mifflin-St Jeor
    if gender == 'male':
        bmr = 10 * weight + 6.25 * height - 5 * age + 5
    else:
        bmr = 10 * weight + 6.25 * height - 5 * age - 161
    
    # คำนวณ TDEE (Total Daily Energy Expenditure) สำหรับคนที่ออกกำลังกายปานกลาง
    tdee = bmr * 1.55
    
    # กำหนดเป้าหมายแคลอรี่ตามน้ำหนักเป้าหมาย
    weight_difference = weight - target_weight
    
    if weight_difference > 0:  # ต้องการลดน้ำหนัก
        # ลดแคลอรี่ 500 kcal ต่อวันเพื่อลดน้ำหนัก 0.5 kg ต่อสัปดาห์
        daily_calories = tdee - 500
    elif weight_difference < 0:  # ต้องการเพิ่มน้ำหนัก
        # เพิ่มแคลอรี่ 500 kcal ต่อวันเพื่อเพิ่มน้ำหนัก 0.5 kg ต่อสัปดาห์
        daily_calories = tdee + 500
    else:  # ต้องการรักษาน้ำหนัก
        daily_calories = tdee
    
    return int(daily_calories)

def generate_meal_plan(age_group):
        meals = {
            "เด็ก": {
                "breakfast": ["ข้าวต้มหมูสับ + ผักโขม", "โจ๊กไก่ + ไข่ต้ม", "ขนมปัง + นมสด + กล้วย", "ซีเรียล + นมสด + ผลไม้"],
                "lunch": ["ข้าวผัดไก่ + แกงจืดมะระยัดไส้", "ข้าว + ปลาทอด + ผัดผักคะน้า", "ข้าว + ไข่เจียว + ต้มจืดวุ้นเส้น", "ข้าว + ผัดหมูใส่ผัก + น้ำซุป"],
                "dinner": ["ข้าว + ผัดผักรวม + ไก่ตุ๋น", "ข้าวต้มปลา + ผักต้ม", "ข้าว + แกงเลียงผักรวม + ไข่ต้ม", "โจ๊กหมู + ผักต้ม"]
            },
            "วัยรุ่น": {
                "breakfast": ["ข้าวโอ๊ต + ผลไม้ + นม", "ขนมปังโฮลวีต + ไข่ต้ม + นมสด", "ข้าวกล้อง + ไก่ผัดขิง", "โยเกิร์ต + กราโนล่า + ผลไม้"],
                "lunch": ["ข้าวกล้อง + สลัดไก่ย่าง", "ข้าว + ปลานึ่งมะนาว + ผักต้ม", "ข้าวผัดผัก + ไข่ดาว + ซุปผัก", "ข้าว + แกงส้มผักรวม + ปลาทู"],
                "dinner": ["สลัดผักรวม + อกไก่ย่าง", "ข้าวกล้อง + ต้มยำกุ้งน้ำใส", "ข้าว + ผัดผักโขมใส่เต้าหู้", "ซุปผัก + ขนมปังโฮลวีต"]
            },
            "ผู้ใหญ่": {
                "breakfast": ["ขนมปังโฮลวีต + ไข่ลวก", "โอ๊ตมีล + ผลไม้", "ข้าวกล้อง + ผัดผักไข่", "โยเกิร์ต + ขนมปังโฮลวีต"],
                "lunch": ["ข้าวกล้อง + อกไก่ย่าง + ผัดผัก", "สเต็กปลา + มันต้ม", "ข้าวยำไก่แซ่บ", "ข้าว + แกงเลียง + ไข่ต้ม"],
                "dinner": ["ข้าว + ผัดบล็อกโคลีใส่เต้าหู้", "สลัดทูน่า + ขนมปังโฮลวีต", "ข้าวต้ม + ไข่ต้ม + ผักลวก", "ซุปฟักทอง"]
            }
        }

        meal_plan = f"<h3>🍽️ แผนอาหารสำหรับ{age_group}</h3>"
        meal_plan += """
        <table>
          <tr>
            <th>มื้ออาหาร</th>
            <th>เมนูตัวอย่าง</th>
          </tr>
        """

        for meal_time in ["breakfast", "lunch", "dinner"]:
            if age_group in meals:
                menu_list = meals[age_group][meal_time]
            else:
                menu_list = meals["ผู้ใหญ่"][meal_time]
            
            samples = random.sample(menu_list, 2) if len(menu_list) >= 2 else menu_list
            menu_str = ", ".join(samples)
            meal_name = {"breakfast":"เช้า", "lunch":"กลางวัน", "dinner":"เย็น"}[meal_time]
            meal_plan += f"""
            <tr>
              <td>{meal_name}</td>
              <td>{menu_str}</td>
            </tr>
            """

        meal_plan += "</table>"
        
        # เพิ่มคำแนะนำสำหรับเด็กและวัยรุ่น
        if age_group in ["เด็ก", "วัยรุ่น"]:
            meal_plan += """
            <div style="background-color: #fff3cd; padding: 15px; border-radius: 5px; border-left: 4px solid #ffc107; margin-top: 15px;">
              <strong>💡 คำแนะนำสำหรับ""" + age_group + """:</strong><br>
              ในวัยนี้ยังคงต้องใช้สารอาหารในการเจริญเติบโต แค่ลดอาหารขยะ ก็เพียงพอ
            </div>
            """
        
        return meal_plan

@app.route('/', methods=['GET', 'POST'])
def index():
        name = gender = gender_label = age = weight = height = target_weight = None
        workout_schedule = meal_plan = None

        if request.method == 'POST':
            name = request.form.get('name')
            gender = request.form.get('gender')
            gender_label = "ชาย" if gender == "male" else "หญิง"
            age = request.form.get('age')
            weight = request.form.get('weight')
            height = request.form.get('height')
            target_weight = request.form.get('target_weight')

            workout_schedule, age_group, bmi, bmi_category = generate_workout_schedule(age, weight, height, gender)
            meal_plan = generate_meal_plan(age_group)
            daily_calories = calculate_daily_calories(age, weight, height, gender, target_weight)

        return render_template_string(
            html_page,
            name=name,
            gender=gender,
            gender_label=gender_label,
            age=age,
            weight=weight,
            height=height,
            target_weight=target_weight,
            workout_schedule=workout_schedule,
            meal_plan=meal_plan,
            daily_calories=daily_calories if 'daily_calories' in locals() else None,
            bmi=bmi if 'bmi' in locals() else None,
            bmi_category=bmi_category if 'bmi_category' in locals() else None
        )

if __name__ == '__main__':
        app.run(host='0.0.0.0', port=5000, debug=True)