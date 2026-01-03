# 创建数据库 attendance_db_2
CREATE DATABASE attendance_db_2;

# 使用数据库 attendance_db
USE attendance_db_2;

# 创建 users 表
CREATE TABLE users (
    id          INT                                     AUTO_INCREMENT PRIMARY KEY,
    username    VARCHAR(50)                             NOT NULL UNIQUE,
    password    VARCHAR(100)                            NOT NULL,
    name        VARCHAR(50)                             NOT NULL,
    role        ENUM('student', 'teacher', 'admin')     NOT NULL,
    device_id   VARCHAR(100)                            NOT NULL
);

# # 插入10条数据
# INSERT INTO users (username, password, name, role, device_id) VALUES
# -- 学生（6条），学号以 312400 开头，密码为6位数字
# ('3124000001', '123456', '张伟', 'student', 'aB3xK9mQ2nR7vLpE'),
# ('3124000002', '234567', '李娜', 'student', 'Z8qW4eY1uI6oP0sD'),
# ('3124000003', '345678', '王强', 'student', 'M5nB7vC9xZ2lK4jH'),
# ('3124000004', '456789', '刘洋', 'student', 'F1gT3rY8uI0oP6aS'),
# ('3124000005', '567890', '陈静', 'student', 'Q9wE4rT7yU2iO5pL'),
# ('3124000006', '654321', '赵磊', 'student', 'N6mK1bV8cX3zL9qW'),
# 
# -- 老师（2条），工号以 00 开头
# ('00000001', '112233', '王建国', 'teacher', 'H4jK8mN2bV5cX9zQ'),
# ('00000002', '445566', '李秀英', 'teacher', 'P7oI1uY6tR3eW0qA'),
# 
# -- 管理员（2条），使用真实姓名，6位数字密码
# ('admin01', '778899', '张明', 'admin', 'D2fG5hJ8kL1mN4bV'),
# ('admin02', '998877', '李华', 'admin', 'X9cV6bN3mQ7wE0rT');


# 创建 courses 表
CREATE TABLE courses (
    id  INT AUTO_INCREMENT PRIMARY KEY,
    course_name VARCHAR(100) NOT NULL,
    teacher_id INT NOT NULL,
    FOREIGN KEY (teacher_id) REFERENCES users(id)
);

# 创建 schedules 表
CREATE TABLE schedules (
    id INT AUTO_INCREMENT PRIMARY KEY,
    course_id INT NOT NULL,
    day_of_week TINYINT NOT NULL,  -- 1=周一, 7=周日
    start_time TIME NOT NULL,      -- 如 '08:00:00'
    end_time TIME NOT NULL,        -- 如 '09:40:00'
    location_lat DECIMAL(10, 8) NOT NULL,   -- 上课地点纬度
    location_lng DECIMAL(11, 8) NOT NULL,   -- 上课地点经度
    FOREIGN KEY (course_id) REFERENCES courses(id)
);

# 创建 enrollments 表
CREATE TABLE enrollments (
    student_id INT,
    course_id INT,
    PRIMARY KEY (student_id, course_id),
    FOREIGN KEY (student_id) REFERENCES users(id),
    FOREIGN KEY (course_id) REFERENCES courses(id)
);


-- 创建 attendance_sessions 表
CREATE TABLE attendance_sessions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    course_id INT NOT NULL, -- 什么课
    teacher_id INT NOT NULL,    -- 什么老师的课
    start_time DATETIME NOT NULL,
    end_time DATETIME NOT NULL,             -- 比如允许10分钟内签到
    location_lat DECIMAL(10, 8) NOT NULL,
    location_lng DECIMAL(11, 8) NOT NULL,   -- 老师位置
    status ENUM('active', 'finished') DEFAULT 'active', -- 是否还可以签到
    FOREIGN KEY (course_id) REFERENCES courses(id),
    FOREIGN KEY (teacher_id) REFERENCES users(id)
);


# 创建 attendances 表
CREATE TABLE attendances (
    id INT AUTO_INCREMENT PRIMARY KEY,
    session_id INT NOT NULL,
    student_id INT NOT NULL,
    course_id INT NOT NULL,
    check_time DATETIME NOT NULL,
    student_lat DECIMAL(10, 8),
    student_lng DECIMAL(11, 8),
    teacher_lat DECIMAL(10, 8),
    teacher_lng DECIMAL(11, 8),
    status ENUM('present') DEFAULT 'present',
    FOREIGN KEY (session_id) REFERENCES attendance_sessions(id),
    FOREIGN KEY (student_id) REFERENCES users(id),
    FOREIGN KEY (course_id) REFERENCES courses(id)
);