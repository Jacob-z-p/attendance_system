# 📱 移动考勤管理系统（后端）

> 基于 Python + Flask + MySQL 的高校移动考勤系统后端，支持 GPS 定位签到、设备防代签、课表查询与 Excel 导出。

## 🌟 项目简介

本系统旨在解决传统课堂点名效率低下的问题，利用学生智能手机的 **GPS 定位** 和 **唯一设备号**，实现高效、防作弊的移动考勤。教师可一键发起考勤，学生在教室范围内通过 APP 签到，系统自动记录并生成报表。

- ✅ 支持学生、教师、管理员三类角色  
- ✅ 基于位置与时间的智能签到校验  
- ✅ 防代签机制（绑定设备 ID）  
- ✅ 个人课表查询  
- ✅ 考勤记录导出为 `.xls` 文件  

---

---

## 🛠 技术栈

- **后端框架**：Python + Flask
- **数据库**：MySQL
- **依赖库**：
  - `Flask`
  - `PyMySQL`
  - `xlwt`（Excel 导出）
- **开发工具**：Postman（API 测试）

---

## 📦 快速启动

### 1. 克隆项目
```bash
git clone https://github.com/Jacob-zp/attendance_system.git
cd attendance_system
```

### 2. 安装依赖
```bash
pip install flask pymysql xlwt
```

### 3. 配置数据库
- 创建 MySQL 数据库：`attendance_db`
- 导入 `schema.sql`（或手动执行建表语句）
- 修改 `app.py` 中的 `DB_CONFIG`：
  ```python
  DB_CONFIG = {
      'host': 'localhost',
      'user': 'your_mysql_user',
      'password': 'your_password',
      'database': 'attendance_db',
      'charset': 'utf8mb4'
  }
  ```

### 4. 启动服务
```bash
python app.py
```
> 默认运行在 `http://localhost:5000`

---


## 后端实现细节

### 项目架构

本项目采用单体架构，使用 Flask 框架构建 RESTful API。主要组件包括：

- **路由层**: 处理 HTTP 请求和响应
- **业务逻辑层**: 实现核心业务逻辑
- **数据访问层**: 与 MySQL 数据库交互
- **配置层**: 数据库连接配置和应用设置

### 数据库连接配置

```python
DB_CONFIG = {
    'host': 'localhost',    # 数据库主机地址
    'user': 'root',         # 数据库用户名
    'password': '123456',   # 数据库密码
    'database': 'attendance_db_2', # 数据库名
    'charset': 'utf8mb4',   # 字符集
}
```

使用 PyMySQL 进行数据库连接，通过连接池模式管理数据库连接，确保线程安全和性能。

### API 设计原则

#### RESTful 设计
- 使用标准 HTTP 方法 (GET, POST, PUT, DELETE)
- 使用有意义的 URL 路径
- 统一的响应格式

#### 响应格式
```json
{
    "code": 200,
    "msg": "操作成功",
    "data": {}
}
```

- `code`: HTTP 状态码或自定义业务码
- `msg`: 操作结果消息
- `data`: 响应数据（可选）

### 核心功能实现

#### 1. 用户认证与授权
- **实现方式**: 基于用户名和密码的认证
- **安全措施**: 
  - 参数化查询防止 SQL 注入
  - 设备ID验证机制
  - 角色权限控制
- **数据库操作**: 
  ```python
  sql = "SELECT id, username, name, role FROM users WHERE username = %s AND password = %s"
  cursor.execute(sql, (username, password))
  ```

#### 2. 考勤签到逻辑
- **时间验证**: 比较当前时间与考勤会话时间窗口
  ```python
  # 将字符串格式的时间转换为datetime对象进行比较
  start_time = datetime.datetime.strptime(str(session['start_time']), '%Y-%m-%d %H:%M:%S')
  end_time = datetime.datetime.strptime(str(session['end_time']), '%Y-%m-%d %H:%M:%S')
  if not (start_time <= now <= end_time):
  ```
- **位置验证**: 通过经纬度差值判断距离
  ```python
  # 简化距离校验：1度 ≈ 111 km，0.001度 ≈ 111米
  lat_diff = abs(float(lat) - float(session['teacher_lat']))
  lng_diff = abs(float(lng) - float(session['teacher_lng']))
  # 粗略判断：经纬度偏移不超过 0.001（约111米）
  if lat_diff > 0.001 or lng_diff > 0.001:
  ```
- **业务验证**:
  - 检查考勤会话状态
  - 验证设备ID匹配
  - 验证学生选课关系

#### 3. 数据库事务管理
- **连接管理**: 使用 try-catch-finally 模式确保连接正确关闭
- **事务提交**: 使用 conn.commit() 确保数据一致性
- **异常处理**: 捕获数据库异常并返回适当错误信息

#### 4. Excel 导出功能
- **实现方式**: 使用 xlwt 库生成 Excel 文件
- **内存管理**: 使用 BytesIO 在内存中操作文件
- **文件流**: 使用 send_file 提供文件下载

### 错误处理机制

#### 异常捕获
```python
try:
    # 业务逻辑
except Exception as e:
    # 错误处理
    return jsonify({'code': 500, 'msg': f'操作失败: {str(e)}'}), 500
```

#### 错误码定义
- **200**: 成功
- **201**: 创建成功
- **400**: 请求参数错误
- **401**: 未授权
- **403**: 无权限
- **404**: 资源不存在
- **409**: 冲突
- **500**: 服务器内部错误

## 数据库设计

### 表结构

#### 1. users 表
存储系统中所有用户的信息，包括学生、教师和管理员。

| 字段名 | 数据类型 | 约束 | 说明 |
|--------|----------|------|------|
| id | INT | AUTO_INCREMENT PRIMARY KEY | 用户唯一标识 |
| username | VARCHAR(50) | NOT NULL UNIQUE | 用户名（学号/工号） |
| password | VARCHAR(100) | NOT NULL | 密码 |
| name | VARCHAR(50) | NOT NULL | 姓名 |
| role | ENUM('student', 'teacher', 'admin') | NOT NULL | 用户角色 |
| device_id | VARCHAR(100) | NOT NULL | 设备ID（用于身份验证） |

#### 2. courses 表
存储课程信息，与教师关联。

| 字段名 | 数据类型 | 约束 | 说明 |
|--------|----------|------|------|
| id | INT | AUTO_INCREMENT PRIMARY KEY | 课程唯一标识 |
| course_name | VARCHAR(100) | NOT NULL | 课程名称 |
| teacher_id | INT | FOREIGN KEY REFERENCES users(id) | 授课教师ID |

#### 3. schedules 表
存储课程时间表，定义上课时间和地点。

| 字段名 | 数据类型 | 约束 | 说明 |
|--------|----------|------|------|
| id | INT | AUTO_INCREMENT PRIMARY KEY | 课表唯一标识 |
| course_id | INT | FOREIGN KEY REFERENCES courses(id) | 课程ID |
| day_of_week | TINYINT | NOT NULL | 星期几（1=周一, 7=周日） |
| start_time | TIME | NOT NULL | 开始时间 |
| end_time | TIME | NOT NULL | 结束时间 |
| location_lat | DECIMAL(10, 8) | NOT NULL | 上课地点纬度 |
| location_lng | DECIMAL(11, 8) | NOT NULL | 上课地点经度 |

#### 4. enrollments 表
存储学生选课关系，实现学生与课程的多对多关系。

| 字段名 | 数据类型 | 约束 | 说明 |
|--------|----------|------|------|
| student_id | INT | FOREIGN KEY REFERENCES users(id) | 学生ID |
| course_id | INT | FOREIGN KEY REFERENCES courses(id) | 课程ID |
| 主键 | (student_id, course_id) | PRIMARY KEY | 复合主键 |

#### 5. attendance_sessions 表
存储考勤会话信息，记录教师发起的考勤活动。

| 字段名 | 数据类型 | 约束 | 说明 |
|--------|----------|------|------|
| id | INT | AUTO_INCREMENT PRIMARY KEY | 考勤会话唯一标识 |
| course_id | INT | FOREIGN KEY REFERENCES courses(id) | 课程ID |
| teacher_id | INT | FOREIGN KEY REFERENCES users(id) | 发起考勤的教师ID |
| start_time | DATETIME | NOT NULL | 考勤开始时间 |
| end_time | DATETIME | NOT NULL | 考勤结束时间 |
| location_lat | DECIMAL(10, 8) | NOT NULL | 教师位置纬度 |
| location_lng | DECIMAL(11, 8) | NOT NULL | 教师位置经度 |
| status | ENUM('active', 'finished') | DEFAULT 'active' | 考勤状态 |

#### 6. attendances 表
存储学生考勤记录，记录每次签到详情。

| 字段名 | 数据类型 | 约束 | 说明 |
|--------|----------|------|------|
| id | INT | AUTO_INCREMENT PRIMARY KEY | 考勤记录唯一标识 |
| session_id | INT | FOREIGN KEY REFERENCES attendance_sessions(id) | 考勤会话ID |
| student_id | INT | FOREIGN KEY REFERENCES users(id) | 学生ID |
| course_id | INT | FOREIGN KEY REFERENCES courses(id) | 课程ID |
| check_time | DATETIME | NOT NULL | 签到时间 |
| student_lat | DECIMAL(10, 8) | | 学生签到时的纬度 |
| student_lng | DECIMAL(11, 8) | | 学生签到时的经度 |
| teacher_lat | DECIMAL(10, 8) | | 教师位置纬度（签到时） |
| teacher_lng | DECIMAL(11, 8) | | 教师位置经度（签到时） |
| status | ENUM('present') | DEFAULT 'present' | 考勤状态 |

## 表关系图

```
users (1) -- (N) courses (1) -- (N) schedules
  |                              |
  |                              |
  |                              |
  | (N) enrollments (N) -- (1) courses
  |
  | (N) attendance_sessions (N) -- (1) courses
  |
  | (N) attendances (N) -- (1) attendance_sessions
```

### 详细关系说明

1. **users 与 courses**: 一对多关系
   - 一个教师可以教授多门课程
   - 通过 `courses.teacher_id` 外键关联

2. **users 与 enrollments**: 一对多关系
   - 一个学生可以选修多门课程
   - 通过 `enrollments.student_id` 外键关联

3. **courses 与 enrollments**: 一对多关系
   - 一门课程可以被多个学生选修
   - 通过 `enrollments.course_id` 外键关联

4. **courses 与 schedules**: 一对多关系
   - 一门课程可以有多个上课时间安排
   - 通过 `schedules.course_id` 外键关联

5. **users 与 attendance_sessions**: 一对多关系
   - 一个教师可以发起多个考勤会话
   - 通过 `attendance_sessions.teacher_id` 外键关联

6. **attendance_sessions 与 attendances**: 一对多关系
   - 一个考勤会话可以有多个学生签到记录
   - 通过 `attendances.session_id` 外键关联

7. **users 与 attendances**: 一对多关系
   - 一个学生可以有多个考勤记录
   - 通过 `attendances.student_id` 外键关联

## API 接口说明

### 用户管理接口

#### POST /login
- **功能**: 用户登录
- **参数**: username, password
- **返回**: 用户信息及登录状态

#### POST /register_student
- **功能**: 学生注册
- **参数**: username, password, name, device_id
- **返回**: 注册状态

#### POST /register_teacher
- **功能**: 教师注册
- **参数**: username, password, name, device_id
- **返回**: 注册状态

#### POST /register_admin
- **功能**: 管理员注册
- **参数**: username, password, name, device_id
- **返回**: 注册状态

### 课程管理接口

#### POST /admin/add_course
- **功能**: 管理员添加课程
- **参数**: course_name, teacher_id
- **返回**: 课程ID

#### GET /admin/get_all_courses
- **功能**: 获取所有课程
- **返回**: 课程列表

#### POST /admin/enroll_student
- **功能**: 为学生分配课程
- **参数**: student_id, course_id
- **返回**: 分配状态

#### GET /admin/get_course_students/<int:course_id>
- **功能**: 获取课程学生列表
- **返回**: 学生列表

### 考勤管理接口

#### POST /teacher/start_attendance
- **功能**: 教师发起考勤
- **参数**: teacher_id, course_id, latitude, longitude
- **返回**: 考勤会话ID

#### POST /student/sign_attendance
- **功能**: 学生签到
- **参数**: session_id, student_id, device_id, latitude, longitude
- **返回**: 签到状态

#### GET /attendance/session/<int:session_id>
- **功能**: 获取考勤出勤情况
- **返回**: 已签到和未签到学生列表

#### GET /attendance/student/<int:student_id>
- **功能**: 获取学生考勤记录
- **返回**: 考勤记录列表

### 课表管理接口

#### GET /schedule/<int:user_id>
- **功能**: 获取用户课表
- **返回**: 课表信息

## 数据库初始化

数据库初始化脚本位于 `attendance.sql` 文件中，包含以下操作：

1. 创建 `attendance_db_2` 数据库
2. 创建所有表结构及外键约束
3. 插入示例数据（已注释）

## 安全特性

1. **身份验证**: 通过设备ID验证用户身份
2. **角色控制**: 不同角色有不同的权限
3. **位置验证**: 签到时验证地理位置
4. **时间窗口**: 考勤有时间限制
5. **SQL注入防护**: 使用参数化查询

## 部署说明

1. 安装依赖: `pip install flask pymysql xlwt`
2. 配置数据库连接信息
3. 运行 `app.py` 启动服务
4. 默认端口: 5000

## 错误码说明

- **200**: 成功
- **201**: 创建成功
- **400**: 请求参数错误
- **401**: 未授权
- **403**: 无权限
- **404**: 资源不存在
- **409**: 冲突
- **500**: 服务器内部错误


## 📝 注意事项

- 当前密码为明文存储（教学用途），生产环境请使用 `bcrypt` 加密。
- 位置校验采用简化算法（经纬度差值 ≤ 0.001° ≈ 111 米），高精度场景可替换为 Haversine 公式。
- Excel 导出使用 `xlwt`，仅支持 `.xls` 格式。

---

## 🎯 适用场景

- 高校课堂考勤  
- 培训机构签到  
- 企业内部会议签到  

---

## 🙌 致谢

本项目为实现考勤签到目的开发，目前后端已完成，暂未实现Android移动端的开发，欢迎 Star ⭐、Fork 和贡献！

> 开发者：张鹏、彭泓亮、赵一沣
> 完成时间：2026年1月