# app.py
# 基于 Flask 的考勤管理系统API

from flask import Flask, request, jsonify
import pymysql

# 导入xlwt库用于生成Excel文件，BytesIO用于内存操作，send_file用于发送文件
import xlwt
from io import BytesIO
from flask import send_file

# 创建 Flask 应用实例
app = Flask(__name__)

# 数据库配置 - 连接MySQL数据库所需要的参数
DB_CONFIG = {
    'host': 'localhost',    # 数据库主机地址
    'user': 'root',         # 数据库用户名
    'password': '123456',   # 数据库密码
    'database': 'attendance_db_2', # 数据库名
    'charset': 'utf8mb4',   # 字符集
}

# API 端口说明
# /login - 用户登录接口


# HTTP 状态码说明
# 200 - 成功
# 201 - 创建成功
# 400 - 请求参数错误
# 401 - 未授权(登录失败)
# 404 - 资源不存在
# 409 - 冲突(如用户名已存在)
# 500 - 服务器内部错误


# 登录端口
@app.route('/login', methods=['POST'])
def login():
    """
    用户登录接口

    功能：验证用户名和密码，返回用户信息
    方法：POST
    参数：
    - username: 用户名
    - password: 密码
    返回：
    - code: 状态码
    - msg: 消息
    - data: 用户信息(成功时)
    """
    # 从请求中获取 JSON 数据
    data = request.get_json()
    # 提取用户名和密码
    username = data.get('username')
    password = data.get('password')

    # 验证参数是否完整
    if not username or not password:
        return jsonify({'code':400, 'msg':'缺少用户名或密码'}), 400

    try:
        # 连接数据库
        conn = pymysql.connect(**DB_CONFIG)
        # 使用字典游标，返回结果为字典格式
        cursor = conn.cursor(pymysql.cursors.DictCursor)
        # 查询用户信息，使用参数化查询防止SQL注入
        sql = "SELECT id, username, name, role FROM users WHERE username = %s AND password = %s"
        cursor.execute(sql, (username, password))
        # 获取查询结果
        user = cursor.fetchone()
        # 关闭游标和数据库连接
        cursor.close()
        conn.close()

        if user:
            # 登录成功，返回用户信息
            # password 和 device_id 要保密，不能输出
            return jsonify({
                'code': 200,
                'msg': '登录成功',
                'data': {
                    'id': user['id'],
                    'username':user['username'],
                    'name': user['name'],
                    'role': user['role']
                }
            })
        else:
            # 用户名或密码错误
            return jsonify({'code': 401, 'msg': '用户名或密码错误'}), 401
    except Exception as e:
        # 服务器错误
        return jsonify({'code':500, 'msg':f'服务器错误:{str(e)}'}), 500
'''
# 测试1：正确登录测试
POST请求：http://localhost:5000/login
{
  "username": "3124000001",
  "password": "123456"
}
Response:
{
    "code": 200,
    "data": {
        "id": 1,
        "name": "张伟",
        "role": "student",
        "username": "3124000001"
    },
    "msg": "登录成功"
}

# 测试2：用户名或密码缺失测试
POST请求：http://localhost:5000/login
{
  "username": "3124000001",
  "password": ""
}
Response:
{
    "code": 400,
    "msg": "缺少用户名或密码"
}

# 测试3：密码输入错误测试
POST请求：http://localhost:5000/login
{
  "username": "3124000001",
  "password": "123"
}
Response:
{
    "code": 401,
    "msg": "用户名或密码错误"
}
'''


# 学生注册端口
@app.route('/register_student', methods=['POST'])
def register_student():
    """
    学生注册接口

    功能：学生用户注册，创建新学生账户
    方法：POST
    参数：
    - username: 用户名（学号）
    - password: 密码
    - name: 姓名
    - device_id: 设备ID
    返回：
    - code: 状态码（201-注册成功，400-参数错误，409-用户名冲突，500-服务器错误）
    - msg: 消息
    """
    # 从请求中获取JSON数据
    data = request.get_json()
    # 提取注册信息
    username = data.get('username')     # 用户名
    password = data.get('password')     # 密码
    name = data.get('name')             # 姓名
    device_id = data.get('device_id')   # 设备ID

    # 参数校验：检查必须参数
    if not all([username, password, name, device_id]):
        return jsonify({'code':400, 'msg':'缺少必要参数'}), 400

    try:
        # 连接数据库
        conn = pymysql.connect(**DB_CONFIG)
        # 使用字典游标，返回结果为字典格式
        cursor = conn.cursor(pymysql.cursors.DictCursor)

        # 检查用户名是否存在，防止重复注册
        cursor.execute("SELECT id FROM users WHERE username = %s", (username,))
        if cursor.fetchone():
            return jsonify({'code':409, 'msg':'用户名已存在'}), 409

        # 插入新学生记录到 users 表
        sql = """
            INSERT INTO users (username, password, name, role, device_id)
            VALUES (%s, %s, %s, 'student', %s)
        """
        # 执行 SQL 插入语句，使用参数化查询防止 SQL 注入
        cursor.execute(sql, (username, password, name, device_id))

        # 提交事务，确保数据写入数据库
        conn.commit()   # 提交事务
        # 关闭游标和数据库连接
        cursor.close()
        conn.close()

        # 返回注册成功响应
        return jsonify({'code':201, 'msg':'学生用户注册成功'})

    except Exception as e:
        # 捕获异常并返回错误信息
        return jsonify({'code':500, 'msg':f'注册失败:{str(e)}'}), 500
'''
# 测试1：成功注册测试
POST请求：http://localhost:5000/register_student
{
    "username": "3124001460",
    "password": "135246",
    "name": "张鹏",
    "device_id": "z12p34ghy36hi8T6"
}
Response:
{
    "code": 201,
    "msg": "学生用户注册成功"
}

# 测试2：用户名已存在测试
POST请求：http://localhost:5000/register_student
{
    "username": "3124001460",
    "password": "135246",
    "name": "张鹏",
    "device_id": "z12p34ghy36hi8T6"
}
Response:
{
    "code": 409,
    "msg": "用户名已存在"
}
'''


# 教师注册端口
@app.route('/register_teacher', methods=['POST'])
def register_teacher():
    """
    教师注册接口

    功能：教师用户注册，创建新教师账户
    方法：POST
    参数：
    - username: 用户名
    - password: 密码
    - name: 姓名
    - device_id: 设备ID
    返回：
    - code: 状态码（201-注册成功，400-参数错误，409-用户名冲突，500-服务器错误）
    - msg: 消息
    """
    # 从请求中获取JSON数据
    data = request.get_json()
    # 提取注册信息
    username = data.get('username')
    password = data.get('password')
    name = data.get('name')
    device_id = data.get('device_id')   # 设备ID

    # 参数校验：检查必需参数
    if not all([username, password, name, device_id]):
        return jsonify({'code':400, 'msg':'缺少必要参数'}), 400

    try:
        # 连接数据库
        conn = pymysql.connect(**DB_CONFIG)
        # 使用字典游标，返回结果为字典格式
        cursor = conn.cursor(pymysql.cursors.DictCursor)

        # 检查用户名是否存在，防止重复注册
        cursor.execute("SELECT id FROM users WHERE username = %s", (username,))
        if cursor.fetchone():
            return jsonify({'code':409, 'msg':'用户名已存在'}), 409

        # 插入新教师记录到 users 表
        sql = """
                INSERT INTO users (username, password, name, role, device_id)
                VALUES (%s, %s, %s, 'teacher', %s)
        """
        # 执行 SQL 插入语句，使用参数化查询防止 SQL 注入
        cursor.execute(sql, (username, password, name, device_id))

        # 提交事务，确保数据写入数据库
        conn.commit()   # 提交事务
        # 关闭游标和数据库连接
        cursor.close()
        conn.close()

        # 返回注册成功响应
        return jsonify({'code':201, 'msg':'教师用户注册成功'})

    except Exception as e:
        # 捕获异常并返回错误信息
        return jsonify({'code':500, 'msg':f'注册失败:{str(e)}'}), 500
'''
# 测试1：成功注册测试
POST请求：http://localhost:5000/register_teacher
{
    "username": "00000003",
    "password": "666666",
    "name": "黄永慧",
    "device_id": "ab3p34gh67390rT6"
}
Response:
{
    "code": 201,
    "msg": "教师用户注册成功"
}

# 测试2：用户名已存在测试
POST请求：http://localhost:5000/register_teacher
{
    "username": "00000003",
    "password": "666666",
    "name": "黄永慧",
    "device_id": "ab3p34gh67390rT6"
}
Response:
{
    "code": 409,
    "msg": "用户名已存在"
}
'''


# 管理员注册端口
@app.route('/register_admin', methods=['POST'])
def register_admin():
    """
        管理员注册接口

        功能：管理员用户注册，创建管理员账户
        方法：POST
        参数：
        - username: 用户名
        - password: 密码
        - name: 姓名
        - device_id: 设备ID
        返回：
        - code: 状态码（201-注册成功，400-参数错误，409-用户名冲突，500-服务器错误）
        - msg: 消息
        """
    # 从请求中获取JSON数据
    data = request.get_json()
    # 提取注册信息
    username = data.get('username')
    password = data.get('password')
    name = data.get('name')
    device_id = data.get('device_id')  # 设备ID

    # 参数校验：检查必需参数
    if not all([username, password, name, device_id]):
        return jsonify({'code': 400, 'msg': '缺少必要参数'}), 400

    try:
        # 连接数据库
        conn = pymysql.connect(**DB_CONFIG)
        # 使用字典游标，返回结果为字典格式
        cursor = conn.cursor(pymysql.cursors.DictCursor)

        # 检查用户名是否存在，防止重复注册
        cursor.execute("SELECT id FROM users WHERE username = %s", (username,))
        if cursor.fetchone():
            return jsonify({'code': 409, 'msg': '用户名已存在'}), 409

        # 插入新教师记录到 users 表
        sql = """
                INSERT INTO users (username, password, name, role, device_id)
                VALUES (%s, %s, %s, 'admin', %s)
        """
        # 执行 SQL 插入语句，使用参数化查询防止 SQL 注入
        cursor.execute(sql, (username, password, name, device_id))

        # 提交事务，确保数据写入数据库
        conn.commit()  # 提交事务
        # 关闭游标和数据库连接
        cursor.close()
        conn.close()

        # 返回注册成功响应
        return jsonify({'code': 201, 'msg': '管理员用户注册成功'})

    except Exception as e:
        # 捕获异常并返回错误信息
        return jsonify({'code': 500, 'msg': f'注册失败:{str(e)}'}), 500
'''
# 测试1：成功注册测试
POST请求：http://localhost:5000/register_admin
{
    "username": "admin03",
    "password": "111111",
    "name": "张飞",
    "device_id": "123p3abc673906h7"
}
Response:
{
    "code": 201,
    "msg": "管理员用户注册成功"
}

# 测试2：用户名已存在测试
POST请求：http://localhost:5000/register_admin
{
    "username": "admin03",
    "password": "111111",
    "name": "张飞",
    "device_id": "123p3abc673906h7"
}
Response:
{
    "code": 409,
    "msg": "用户名已存在"
}
'''


# 管理员添加课程端口
@app.route('/admin/add_course', methods=['POST'])
def add_course():
    """
    管理员添加课程接口

    功能：创建新的课程并分配给教师
    方法：POST
    参数：
    - course_name: 课程名称
    - teacher_id: 教师ID
    返回：
    - code: 状态码
    - msg: 消息
    """
    data = request.get_json()
    course_name = data.get('course_name')
    teacher_id = data.get('teacher_id')

    # 验证参数是否完整
    if not all([course_name, teacher_id]):
        return jsonify({'code':400, 'msg':'缺少必要参数'}), 400

    try:
        conn = pymysql.connect(**DB_CONFIG)
        cursor = conn.cursor(pymysql.cursors.DictCursor)

        # 验证课程是否存在
        cursor.execute("SELECT id FROM courses WHERE course_name = %s", (course_name,))
        if cursor.fetchone():
            return jsonify({'code': 409, 'msg': '课程已存在'}), 409

        # 验证教师是否存在
        cursor.execute("SELECT id FROM users WHERE id = %s AND role = 'teacher'", (teacher_id,))
        if not cursor.fetchone():
            return jsonify({'code':404, 'msg': '教师不存在'}), 404

        # 插入课程记录
        sql = "INSERT INTO courses (course_name, teacher_id) VALUES (%s, %s)"
        cursor.execute(sql, (course_name, teacher_id))
        course_id = cursor.lastrowid
        conn.commit()

        cursor.close()
        conn.close()

        return jsonify({'code': 200, 'msg': '课程添加成功', 'data': {'course_id': course_id}})

    except Exception as e:
        # 捕获异常并返回错误信息
        return jsonify({'code': 500, 'msg': f'添加课程失败: {str(e)}'}), 500
'''
# 测试1：成功添加课程测试
POST请求：http://localhost:5000/admin/add_course
{
    "course_name": "高等数学",
    "teacher_id": "14"
}
Response:
{
    "code": 200,
    "data": {
        "course_id": 1
    },
    "msg": "课程添加成功"
}

# 测试2：重复添加课程测试
POST请求：http://localhost:5000/admin/add_course
{
    "course_name": "高等数学",
    "teacher_id": "14"
}
Response:
{
    "code": 409,
    "msg": "课程已存在"
}

# 测试3：教师不存在测试
POST请求：http://localhost:5000/admin/add_course
{
    "course_name": "离散数学",
    "teacher_id": "1"
}
Response:
{
    "code": 404,
    "msg": "教师不存在"
}
'''


# 管理员获取所有课程端口
@app.route('/admin/get_all_courses', methods=['GET'])
def get_all_courses():
    """
    管理员获取所有课程接口

    功能：获取系统中所有课程及其教师信息
    方法：GET
    返回：
    - code: 状态码
    - msg: 消息
    - data: 课程列表
    """
    try:
        conn = pymysql.connect(**DB_CONFIG)
        cursor = conn.cursor(pymysql.cursors.DictCursor)

        # 查询所有课程及对应的教师信息
        sql = """
            SELECT c.id, c.course_name, u.id AS teacher_id, u.name AS teacher_name
            FROM courses c
            LEFT JOIN users u ON c.teacher_id = u.id
        """
        cursor.execute(sql)
        courses = cursor.fetchall()

        cursor.close()
        conn.close()

        return jsonify({'code': 200, 'msg': '查询成功', 'data': courses})

    except Exception as e:
        return jsonify({'code': 500, 'msg': f'查询失败: {str(e)}'}), 500
'''
# 测试1：获取所有课程
GET请求：http://localhost:5000/admin/get_all_courses
Response:
{
    "code": 200,
    "data": [
        {
            "course_name": "高等数学",
            "id": 1,
            "teacher_id": 14,
            "teacher_name": "曹嘉莉"
        },
        {
            "course_name": "大数据导论",
            "id": 2,
            "teacher_id": 15,
            "teacher_name": "孙为军"
        },
        ......
    ],
    "msg": "查询成功"
}
'''


# 管理员导出课程信息端口
@app.route('/admin/export_courses', methods=['GET'])
def export_courses():
    """
    管理员导出所有课程接口

    功能：将系统中所有课程及其教师信息导出为Excel文件
    方法：GET
    返回：
    - Excel文件下载
    """
    try:
        conn = pymysql.connect(**DB_CONFIG)
        cursor = conn.cursor(pymysql.cursors.DictCursor)

        # 查询所有课程及对应的教师信息
        sql = """
            SELECT c.id, c.course_name, u.id AS teacher_id, u.name AS teacher_name
            FROM courses c
            LEFT JOIN users u ON c.teacher_id = u.id
        """
        cursor.execute(sql)
        courses = cursor.fetchall()

        cursor.close()
        conn.close()

        # 创建 Excel
        workbook = xlwt.Workbook()
        sheet = workbook.add_sheet('课程信息')

        # 表头
        headers = ['课程ID', '课程名称', '教师ID', '教师姓名']
        for col, header in enumerate(headers):
            sheet.write(0, col, header)

        # 数据
        for row, course in enumerate(courses, start=1):
            sheet.write(row, 0, course['id'])
            sheet.write(row, 1, course['course_name'])
            sheet.write(row, 2, course['teacher_id'] if course['teacher_id'] else '')
            sheet.write(row, 3, course['teacher_name'] if course['teacher_name'] else '')

        # 写入内存
        output = BytesIO()
        workbook.save(output)
        output.seek(0)

        return send_file(
            output,
            mimetype='application/vnd.ms-excel',
            as_attachment=True,
            download_name='courses.xls'
        )

    except Exception as e:
        return jsonify({'code': 500, 'msg': f'导出失败: {str(e)}'}), 500
'''
# 测试1：导出成功测试：
GET请求：http://localhost:5000/admin/export_courses
Response:
    导出成功！！！
'''


# 管理员添加课表端口
@app.route('/admin/add_schedule', methods=['POST'])
def add_schedule():
    """
    管理员添加课表接口

    功能：为课程添加上课时间安排
    方法：POST
    参数：
    - course_id: 课程ID
    - day_of_week: 星期几(1=周一, 7=周日)
    - start_time: 开始时间
    - end_time: 结束时间
    - location_lat: 位置纬度
    - location_lng: 位置经度
    返回：
    - code: 状态码
    - msg: 消息
    """
    data = request.get_json()
    course_id = data.get('course_id')
    day_of_week = data.get('day_of_week')
    start_time = data.get('start_time')
    end_time = data.get('end_time')
    location_lat = data.get('location_lat')
    location_lng = data.get('location_lng')

    # 验证参数是否完整
    if not all([course_id, day_of_week, start_time, end_time, location_lat, location_lng]):
        return jsonify({'code': 400, 'msg': '缺少必要参数'}), 400

    try:
        conn = pymysql.connect(**DB_CONFIG)
        cursor = conn.cursor()

        # 验证课程是否存在
        cursor.execute("SELECT id FROM courses WHERE id = %s", (course_id,))
        if not cursor.fetchone():
            return jsonify({'code': 404, 'msg': '课程不存在'}), 404

        # 插入课表记录
        sql = """
            INSERT INTO schedules (course_id, day_of_week, start_time, end_time, location_lat, location_lng)
            VALUES (%s, %s, %s, %s, %s, %s)
        """
        cursor.execute(sql, (course_id, day_of_week, start_time, end_time, location_lat, location_lng))
        conn.commit()

        cursor.close()
        conn.close()

        return jsonify({'code': 200, 'msg': '课表添加成功'})

    except Exception as e:
        return jsonify({'code': 500, 'msg': f'添加课表失败: {str(e)}'}), 500
'''
# 测试1：课表添加成功测试
POST请求：http://localhost:5000/admin/add_schedule
{
    "course_id": "1",
    "day_of_week": "1",
    "start_time": "08:30:00",
    "end_time": "10:00:00",
    "location_lat": "23.03905",
    "location_lng": "113.39779"
}
Response:
{
    "code": 200,
    "msg": "课表添加成功"
}
'''


# 管理员获取所有课表接口
@app.route('/admin/get_all_schedules', methods=['GET'])
def get_all_schedules():
    """
    管理员获取所有课表接口

    功能：获取系统中所有课表信息
    方法：GET
    返回：
    - code: 状态码
    - msg: 消息
    - data: 课表列表
    """
    try:
        conn = pymysql.connect(**DB_CONFIG)
        cursor = conn.cursor(pymysql.cursors.DictCursor)

        # 查询所有课表信息，关联课程和教师信息
        sql = """
            SELECT s.id, s.course_id, c.course_name, u.name AS teacher_name, s.day_of_week, 
                CAST(s.start_time AS CHAR) AS start_time, 
                CAST(s.end_time AS CHAR) AS end_time, 
                s.location_lat, s.location_lng
            FROM schedules s
            JOIN courses c ON s.course_id = c.id
            JOIN users u ON c.teacher_id = u.id
            ORDER BY s.day_of_week, s.start_time
        """
        cursor.execute(sql)
        schedules = cursor.fetchall()

        cursor.close()
        conn.close()

        return jsonify({'code': 200, 'msg': '查询成功', 'data': schedules})

    except Exception as e:
        return jsonify({'code': 500, 'msg': f'查询失败: {str(e)}'}), 500
'''
# 测试1：获取所有课程
GET请求：http://localhost:5000/admin/get_all_schedules
Response:
{
    "code": 200,
    "data": [
        {
            "course_id": 1,
            "course_name": "高等数学",
            "day_of_week": 1,
            "end_time": "10:00:00",
            "id": 1,
            "location_lat": "23.03905000",
            "location_lng": "113.39779000",
            "start_time": "08:30:00",
            "teacher_name": "曹嘉莉"
        },
        {
            "course_id": 2,
            "course_name": "大数据导论",
            "day_of_week": 1,
            "end_time": "12:00:00",
            "id": 2,
            "location_lat": "23.03988000",
            "location_lng": "113.39783000",
            "start_time": "10:30:00",
            "teacher_name": "孙为军"
        },
        ......
    ],
    "msg": "查询成功"
}
'''


# 管理员导出课表信息端口
@app.route('/admin/export_schedules', methods=['GET'])
def export_schedules():
    """
    管理员导出所有课表接口

    功能：将系统中所有课表信息导出为Excel文件
    方法：GET
    返回：
    - Excel文件下载
    """
    try:
        conn = pymysql.connect(**DB_CONFIG)
        cursor = conn.cursor(pymysql.cursors.DictCursor)

        # 查询所有课表信息，关联课程和教师信息
        sql = """
                    SELECT s.id, s.course_id, c.course_name, u.name AS teacher_name, s.day_of_week, 
                        CAST(s.start_time AS CHAR) AS start_time, 
                        CAST(s.end_time AS CHAR) AS end_time, 
                        s.location_lat, s.location_lng
                    FROM schedules s
                    JOIN courses c ON s.course_id = c.id
                    JOIN users u ON c.teacher_id = u.id
                    ORDER BY s.day_of_week, s.start_time
                """
        cursor.execute(sql)
        schedules = cursor.fetchall()

        cursor.close()
        conn.close()

        # 创建 Excel
        workbook = xlwt.Workbook()
        sheet = workbook.add_sheet('课表信息')

        # 表头
        headers = ['课表ID', '课程ID', '课程名称', '教师姓名', '星期几', '开始时间', '结束时间', '纬度',
                   '经度']
        for col, header in enumerate(headers):
            sheet.write(0, col, header)

        # 数据
        for row, schedule in enumerate(schedules, start=1):
            sheet.write(row, 0, schedule['id'])
            sheet.write(row, 1, schedule['course_id'])
            sheet.write(row, 2, schedule['course_name'])
            sheet.write(row, 3, schedule['teacher_name'])
            sheet.write(row, 4, schedule['day_of_week'])
            sheet.write(row, 5, str(schedule['start_time']) if schedule['start_time'] else '')
            sheet.write(row, 6, str(schedule['end_time']) if schedule['end_time'] else '')
            sheet.write(row, 7, str(schedule['location_lat']) if schedule['location_lat'] else '')
            sheet.write(row, 8, str(schedule['location_lng']) if schedule['location_lng'] else '')

        # 写入内存
        output = BytesIO()
        workbook.save(output)
        output.seek(0)

        return send_file(
            output,
            mimetype='application/vnd.ms-excel',
            as_attachment=True,
            download_name='schedules.xls'
        )

    except Exception as e:
        return jsonify({'code': 500, 'msg': f'导出失败: {str(e)}'}), 500
'''
# 测试1：导出所有课表信息测试
GET请求：http://localhost:5000/admin/export_schedules
Response:
    导出成功！！！
'''


# 管理员添加学生课表端口
@app.route('/admin/enroll_student', methods=['POST'])
def enroll_student():
    """
    管理员分配学生到课程接口

    功能：将学生添加到指定课程
    方法：POST
    参数：
    - student_id: 学生ID
    - course_id: 课程ID
    返回：
    - code: 状态码
    - msg: 消息
    """
    data = request.get_json()
    student_id = data.get('student_id')
    course_id = data.get('course_id')

    # 验证参数是否完整
    if not all([student_id, course_id]):
        return jsonify({'code': 400, 'msg': '缺少必要参数'}), 400

    try:
        conn = pymysql.connect(**DB_CONFIG)
        cursor = conn.cursor()

        # 验证学生是否存在
        cursor.execute("SELECT id FROM users WHERE id = %s AND role = 'student'", (student_id,))
        if not cursor.fetchone():
            return jsonify({'code': 404, 'msg': '学生不存在'}), 404

        # 验证课程是否存在
        cursor.execute("SELECT id FROM courses WHERE id = %s", (course_id,))
        if not cursor.fetchone():
            return jsonify({'code': 404, 'msg': '课程不存在'}), 404

        # 检查学生是否已选修该课程
        cursor.execute("SELECT student_id FROM enrollments WHERE student_id = %s AND course_id = %s",
                       (student_id, course_id))
        if cursor.fetchone():
            return jsonify({'code': 409, 'msg': '学生已选修该课程'}), 409

        # 插入选课记录
        sql = "INSERT INTO enrollments (student_id, course_id) VALUES (%s, %s)"
        cursor.execute(sql, (student_id, course_id))
        conn.commit()

        cursor.close()
        conn.close()

        return jsonify({'code': 200, 'msg': '学生选课成功'})

    except Exception as e:
        return jsonify({'code': 500, 'msg': f'学生选课失败: {str(e)}'}), 500
'''
# 测试1：添加成功测试
POST请求：http://localhost:5000/admin/enroll_student
{
    "student_id": "1",
    "course_id": "1"
}
Response:
{
    "code": 200,
    "msg": "学生选课成功"
}

# 测试2：重复选课测试
POST请求：http://localhost:5000/admin/enroll_student
{
    "student_id": "1",
    "course_id": "1"
}
Response:
{
    "code": 409,
    "msg": "学生已选修该课程"
}

# 测试3：学生不存在测试
POST请求：http://localhost:5000/admin/enroll_student
{
    "student_id": "7",  -- 不是学生，是老师
    "course_id": "2"
}
Response:
{
    "code": 404,
    "msg": "学生不存在"
}

# 测试3：课程不存在测试
POST请求：http://localhost:5000/admin/enroll_student
{
    "student_id": "1"
    "course_id": "17"   -- 课程不存在
}
Response:
{
    "code": 404,
    "msg": "课程不存在"
}
'''



# 管理员获取课程学生列表接口
@app.route('/admin/get_course_students/<int:course_id>', methods=['GET'])
def get_course_students(course_id):
    """
    管理员获取课程学生列表接口

    功能：获取指定课程的所有学生
    方法：GET
    参数：
    - course_id: 课程ID
    返回：
    - code: 状态码
    - msg: 消息
    - data: 学生列表
    """
    try:
        conn = pymysql.connect(**DB_CONFIG)
        cursor = conn.cursor(pymysql.cursors.DictCursor)

        # 查询指定课程的学生列表
        sql = """
            SELECT u.id, u.username, u.name
            FROM users u
            JOIN enrollments e ON u.id = e.student_id
            WHERE e.course_id = %s AND u.role = 'student'
        """
        cursor.execute(sql, (course_id,))
        students = cursor.fetchall()

        cursor.close()
        conn.close()

        return jsonify({'code': 200, 'msg': '查询成功', 'data': students})

    except Exception as e:
        return jsonify({'code': 500, 'msg': f'查询失败: {str(e)}'}), 500
'''
# 测试1：查询成功测试
GET请求：http://localhost:5000/admin/get_course_students/1
Response:
{
    "code": 200,
    "data": [
        {
            "id": 1,
            "name": "张伟",
            "username": "3124000001"
        },
        {
            "id": 6,
            "name": "赵磊",
            "username": "3124000006"
        }
    ],
    "msg": "查询成功"
}
-- 完全正确！！！
'''


# 获取用户课表接口
@app.route('/schedule/<int:user_id>', methods=['GET'])
def get_schedule(user_id):
    """
    获取用户课表接口

    功能：根据用户角色返回对应的课程表
    方法：GET
    参数：
    - user_id: 用户ID
    返回：
    - code: 状态码
    - msg: 消息
    - data: 课程表列表
    """
    try:
        # 连接数据库
        conn = pymysql.connect(**DB_CONFIG)
        # 使用字典游标
        cursor = conn.cursor(pymysql.cursors.DictCursor)

        # 根据用户ID查询用户角色
        cursor.execute("SELECT role FROM users WHERE id = %s", (user_id,))
        user = cursor.fetchone()
        if not user:
            return jsonify({'code': 404, 'msg': '用户不存在'}), 404

        schedule_list = []

        if user['role'] == 'teacher':
            # 教师：查询他教授的所有课程的课表
            sql = """
                SELECT c.course_name, s.day_of_week, 
                CAST(s.start_time AS CHAR) AS start_time,   -- 转成字符串    因为json无法识别 time
                CAST(s.end_time AS CHAR) AS end_time,       -- 转成字符串
                       s.location_lat, s.location_lng
                FROM courses c
                JOIN schedules s ON c.id = s.course_id
                WHERE c.teacher_id = %s
                ORDER BY s.day_of_week, s.start_time
            """
            cursor.execute(sql, (user_id,))
            schedule_list = cursor.fetchall()

        elif user['role'] == 'student':
            # 学生：查询他选修的所有课程的课表
            sql = """
                SELECT c.course_name, s.day_of_week, 
                CAST(s.start_time AS CHAR) AS start_time,   -- 转成字符串 
                CAST(s.end_time AS CHAR) AS end_time,       -- 转成字符串
                       s.location_lat, s.location_lng
                FROM enrollments e
                JOIN courses c ON e.course_id = c.id
                JOIN schedules s ON c.id = s.course_id
                WHERE e.student_id = %s
                ORDER BY s.day_of_week, s.start_time
            """
            cursor.execute(sql, (user_id,))
            schedule_list = cursor.fetchall()

        else:
            # 管理员：暂无课表
            schedule_list = []

        cursor.close()
        conn.close()

        return jsonify({
            'code': 200,
            'msg': '查询成功',
            'data': schedule_list
        })

    except Exception as e:
        # 查询失败
        return jsonify({'code': 500, 'msg': f'查询失败: {str(e)}'}), 500
'''
# 测试1：学生课表查询测试
GET请求：http://localhost:5000/schedule/11
Response:
{
    "code": 200,
    "data": [
        {
            "course_name": "大数据导论",
            "day_of_week": 1,
            "end_time": "12:00:00",
            "location_lat": "23.03988000",
            "location_lng": "113.39783000",
            "start_time": "10:30:00"
        },
        {
            "course_name": "大学英语",
            "day_of_week": 2,
            "end_time": "10:00:00",
            "location_lat": "23.03905000",
            "location_lng": "113.39779000",
            "start_time": "08:30:00"
        },
        ......
    ],
    "msg": "查询成功"
}

# 测试2：老师课表查询测试
GET请求：http://localhost:5000/schedule/12     -- 黄永慧老师
Response:
{
    "code": 200,
    "data": [
        {
            "course_name": "数据库原理及应用",
            "day_of_week": 4,
            "end_time": "16:00:00",
            "location_lat": "23.03902000",
            "location_lng": "113.39624000",
            "start_time": "14:30:00"
        }
    ],
    "msg": "查询成功"
}

# 测试3：管理员课表查询测试
GET请求：http://localhost:5000/schedule/9
Response:
{
    "code": 200,
    "data": [],
    "msg": "查询成功"
}

# 测试4：非用户测试
GET请求：http://localhost:5000/schedule/29     -- 用户不存在
Response:
{
    "code": 404,
    "msg": "用户不存在"
}
'''

# 教师开始考勤接口
@app.route('/teacher/start_attendance', methods=['POST'])
def start_attendance():
    """
    开始考勤接口

    功能：教师发起考勤，创建考勤会话
    方法：POST
    参数：
    - teacher_id: 教师ID
    - course_id: 课程ID
    - latitude: 纬度
    - longitude: 经度
    返回：
    - code: 状态码
    - msg: 消息
    - data: 会话ID
    """
    # 从请求中获取JSON数据
    data = request.get_json()
    # 提取考勤信息
    teacher_id = data.get('teacher_id')
    course_id = data.get('course_id')
    lat = data.get('latitude')
    lng = data.get('longitude')

    # 验证参数是否完整
    if not all([teacher_id, course_id, lat, lng]):
        return jsonify({'code': 400, 'msg': '缺少参数'}), 400

    try:
        # 连接数据库
        conn = pymysql.connect(**DB_CONFIG)
        # 使用普通游标
        cursor = conn.cursor()

        # 验证教师是否有权限发起此课程的考勤
        cursor.execute("SELECT id FROM courses WHERE id = %s AND teacher_id = %s", (course_id, teacher_id))
        if not cursor.fetchone():
            return jsonify({'code': 403, 'msg': '无权限发起此课程考勤'}), 403

        # 设置考勤时间窗口：当前时间到未来10分钟
        import datetime
        now = datetime.datetime.now()
        end_time = now + datetime.timedelta(minutes=10)

        # 插入考勤会话记录
        sql = """
            INSERT INTO attendance_sessions (course_id, teacher_id, start_time, end_time, location_lat, location_lng)
            VALUES (%s, %s, %s, %s, %s, %s)
        """
        cursor.execute(sql, (course_id, teacher_id, now, end_time, lat, lng))
        # 获取新插入记录的ID
        session_id = cursor.lastrowid
        conn.commit()
        cursor.close()
        conn.close()

        return jsonify({
            'code': 200,
            'msg': '考勤已开启',
            'data': {'session_id': session_id}
        })

    except Exception as e:
        # 开启考勤失败
        return jsonify({'code': 500, 'msg': f'开启失败: {str(e)}'}), 500
'''
# 测试1：开启考勤测试
POST请求：http://localhost:5000/teacher/start_attendance
{
    "teacher_id": "14",
    "course_id": "1",
    "latitude": "23.03905",
    "longitude": "113.39779"
}
Response:
{
    "code": 200,
    "data": {
        "session_id": 1
    },
    "msg": "考勤已开启"
}
'''


# 学生签到接口
@app.route('/student/sign_attendance', methods=['POST'])
def sign_attendance():
    """
    签到接口

    功能：学生签到，验证位置和时间
    方法：POST
    参数：
    - session_id: 考勤会话ID
    - student_id: 学生ID
    - device_id: 设备ID
    - latitude: 纬度
    - longitude: 经度
    返回：
    - code: 状态码
    - msg: 消息
    """
    # 从请求中获取JSON数据
    data = request.get_json()
    # 提取签到信息
    session_id = data.get('session_id')
    student_id = data.get('student_id')
    device_id = data.get('device_id')
    lat = data.get('latitude')
    lng = data.get('longitude')

    # 验证参数是否完整
    if not all([session_id, student_id, device_id, lat, lng]):
        return jsonify({'code': 400, 'msg': '缺少必要参数'}), 400

    try:
        # 连接数据库
        conn = pymysql.connect(**DB_CONFIG)
        # 使用字典游标
        cursor = conn.cursor(pymysql.cursors.DictCursor)

        # 步骤1: 获取考勤会话信息
        cursor.execute("""
            SELECT s.course_id, s.teacher_id, 
                CAST(s.start_time AS CHAR) AS start_time, 
                CAST(s.end_time AS CHAR) AS end_time,
                s.location_lat AS teacher_lat, s.location_lng AS teacher_lng
            FROM attendance_sessions s
            WHERE s.id = %s AND s.status = 'active'
        """, (session_id,))
        session = cursor.fetchone()
        if not session:
            return jsonify({'code': 404, 'msg': '无效或已结束的考勤会话'}), 404

        # 步骤2: 验证学生设备ID是否匹配
        cursor.execute("SELECT id FROM users WHERE id = %s AND device_id = %s AND role = 'student'",
                       (student_id, device_id))
        if not cursor.fetchone():
            return jsonify({'code': 403, 'msg': '设备不匹配或非学生账号'}), 403

        # 步骤3: 验证学生是否选修了这门课程
        cursor.execute("SELECT 1 FROM enrollments WHERE student_id = %s AND course_id = %s",
                       (student_id, session['course_id']))
        if not cursor.fetchone():
            return jsonify({'code': 403, 'msg': '未选修此课程'}), 403

        # 步骤4: 检查当前时间是否在考勤有效时间内
        import datetime
        now = datetime.datetime.now()
        # 将字符串格式的时间转换为datetime对象进行比较
        start_time = datetime.datetime.strptime(str(session['start_time']), '%Y-%m-%d %H:%M:%S')
        end_time = datetime.datetime.strptime(str(session['end_time']), '%Y-%m-%d %H:%M:%S')
        if not (start_time <= now <= end_time):
            return jsonify({'code': 400, 'msg': '不在考勤有效时间内'}), 400

        # 步骤5: 位置校验 - 检查学生是否在教室附近
        # 简化距离校验：1度 ≈ 111 km，0.001度 ≈ 111米
        lat_diff = abs(float(lat) - float(session['teacher_lat']))
        lng_diff = abs(float(lng) - float(session['teacher_lng']))
        # 粗略判断：经纬度偏移不超过 0.001（约111米）
        if lat_diff > 0.001 or lng_diff > 0.001:
            return jsonify({'code': 400, 'msg': '不在教室附近，签到失败'}), 400

        # 步骤6: 插入签到记录
        sql = """
            INSERT INTO attendances (session_id, student_id, course_id, check_time,
                                     student_lat, student_lng, teacher_lat, teacher_lng)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """
        cursor.execute(sql, (
            session_id, student_id, session['course_id'], now,
            lat, lng, session['teacher_lat'], session['teacher_lng']
        ))
        conn.commit()
        cursor.close()
        conn.close()

        return jsonify({'code': 200, 'msg': '签到成功！'})

    except Exception as e:
        # 签到失败
        return jsonify({'code': 500, 'msg': f'签到失败: {str(e)}'}), 500
'''
# 测试1：不在有效时间测试
POST请求：http://localhost:5000/student/sign_attendance
{
    "session_id": "1",
    "student_id": "1",
    "device_id": "aB3xK9mQ2nR7vLpE",
    "latitude": "23.03905000",
    "longitude": "113.39779000"
}
Response:
{
    "code": 400,
    "msg": "不在考勤有效时间内"
}

# 测试2：有效时间测试
POST请求：http://localhost:5000/student/sign_attendance
{
    "session_id": "2",
    "student_id": "1",
    "device_id": "aB3xK9mQ2nR7vLpE",
    "latitude": "23.03905000",
    "longitude": "113.39779000"
}
Response:
{
    "code": 200,
    "msg": "签到成功！"
}

# 测试3：设备不匹配测试
POST请求：http://localhost:5000/student/sign_attendance
{
    "session_id": "2",
    "student_id": "1",
    "device_id": "aB3xK9mQ2nR7vLp",
    "latitude": "23.03905000",
    "longitude": "113.39779000"
}
Response:
{
    "code": 403,
    "msg": "设备不匹配或非学生账号"
}

# 测试4：学生与课程不匹配测试
POST请求：http://localhost:5000/student/sign_attendance
{
    "session_id": "2",
    "student_id": "2",
    "device_id": "Z8qW4eY1uI6oP0sD",
    "latitude": "23.03905000",
    "longitude": "113.39779000"
}
Response:
{
    "code": 403,
    "msg": "未选修此课程"
}

# 测试4：距离测试
POST请求：http://localhost:5000/student/sign_attendance
{
    "session_id": "2",
    "student_id": "1",
    "device_id": "aB3xK9mQ2nR7vLpE",
    "latitude": "24.03905000",      -- 纬度+1
    "longitude": "113.39779000"
}
Response:
{
    "code": 400,
    "msg": "不在教室附近，签到失败"
}
'''



# 获取学生考勤记录接口
@app.route('/attendance/student/<int:student_id>', methods=['GET'])
def get_student_attendance(student_id):
    """
    获取学生考勤记录接口

    功能：查询指定学生的考勤记录
    方法：GET
    参数：
    - student_id: 学生ID
    返回：
    - code: 状态码
    - msg: 消息
    - data: 考勤记录列表
    """
    try:
        # 连接数据库
        conn = pymysql.connect(**DB_CONFIG)
        # 使用字典游标
        cursor = conn.cursor(pymysql.cursors.DictCursor)

        # 查询学生的考勤记录，包括课程信息和位置信息
        sql = """
            SELECT a.check_time, c.course_name,
                   a.student_lat, a.student_lng,
                   a.teacher_lat, a.teacher_lng
            FROM attendances a
            JOIN courses c ON a.course_id = c.id
            WHERE a.student_id = %s
            ORDER BY a.check_time DESC
        """
        cursor.execute(sql, (student_id,))
        # 获取所有查询结果
        records = cursor.fetchall()
        cursor.close()
        conn.close()

        return jsonify({
            'code': 200,
            'msg': '查询成功',
            'data': records
        })

    except Exception as e:
        # 查询失败
        return jsonify({'code': 500, 'msg': f'查询失败: {str(e)}'}), 500
'''
# 测试1：成功测试
GET请求：http://localhost:5000/attendance/student/1
Response:
{
    "code": 200,
    "data": [
        {
            "check_time": "Sun, 04 Jan 2026 05:18:05 GMT",
            "course_name": "高等数学",
            "student_lat": "23.03905000",
            "student_lng": "113.39779000",
            "teacher_lat": "23.03905000",
            "teacher_lng": "113.39779000"
        }
    ],
    "msg": "查询成功"
}

# 测试2：无记录测试
GET请求：http://localhost:5000/attendance/student/2
Response:
{
    "code": 200,
    "data": [],
    "msg": "查询成功"
}
'''


# 获取单次考勤出勤情况接口
@app.route('/attendance/session/<int:session_id>', methods=['GET'])
def get_attendance_session_status(session_id):
    """
    获取单次考勤出勤情况接口

    功能：通过session_id获取某次考勤的出勤情况，包括已签到和未签到的学生
    方法：GET
    参数：
    - session_id: 考勤会话ID
    返回：
    - code: 状态码
    - msg: 消息
    - data: 包含已签到和未签到学生列表
    """
    try:
        # 连接数据库
        conn = pymysql.connect(**DB_CONFIG)
        # 使用字典游标
        cursor = conn.cursor(pymysql.cursors.DictCursor)

        # 首先获取考勤会话信息
        session_sql = "SELECT course_id FROM attendance_sessions WHERE id = %s"
        cursor.execute(session_sql, (session_id,))
        session_info = cursor.fetchone()

        if not session_info:
            return jsonify({'code': 404, 'msg': '考勤会话不存在'}), 404

        course_id = session_info['course_id']

        # 获取所有选修该课程的学生
        enrolled_sql = """
            SELECT u.id, u.username, u.name
            FROM users u
            JOIN enrollments e ON u.id = e.student_id
            WHERE e.course_id = %s AND u.role = 'student'
        """
        cursor.execute(enrolled_sql, (course_id,))
        all_students = cursor.fetchall()

        # 获取已签到的学生
        attended_sql = """
            SELECT u.id, u.username, u.name, a.check_time
            FROM users u
            JOIN attendances a ON u.id = a.student_id
            WHERE a.session_id = %s
        """
        cursor.execute(attended_sql, (session_id,))
        attended_students = cursor.fetchall()

        # 计算未签到的学生
        attended_student_ids = {student['id'] for student in attended_students}
        absent_students = [student for student in all_students if student['id'] not in attended_student_ids]

        cursor.close()
        conn.close()

        return jsonify({
            'code': 200,
            'msg': '查询成功',
            'data': {
                'attended_students': attended_students,
                'absent_students': absent_students
            }
        })

    except Exception as e:
        # 查询失败
        return jsonify({'code': 500, 'msg': f'查询失败: {str(e)}'}), 500
'''
# 测试1：获取考勤出勤情况测试
GET请求：http://localhost:5000/attendance/session/1
Response:
{
    "code": 200,
    "data": {
        "absent_students": [
            {
                "id": 11,
                "name": "张鹏",
                "username": "3124001460"
            }
        ],
        "attended_students": [
            {
                "check_time": "Sun, 04 Jan 2026 06:00:14 GMT",
                "id": 4,
                "name": "刘洋",
                "username": "3124000004"
            },
            {
                "check_time": "Sun, 04 Jan 2026 06:00:32 GMT",
                "id": 6,
                "name": "赵磊",
                "username": "3124000006"
            }
        ]
    },
    "msg": "查询成功"
}
'''


# 应用程序入口
# 当直接运行此脚本时，启动Flask开发服务器
if __name__ == '__main__':
    # 启动 Flask 应用
    # debug=True: 启用调试模式，代码更改时自动重启
    # host='0.0.0.0': 允许外部访问
    # port=5000: 监听端口5000
    app.run(debug=True, host='0.0.0.0', port=5000)