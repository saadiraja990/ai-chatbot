CREATE DATABASE IF NOT EXISTS university_helpdesk;

USE university_helpdesk;


-- 1. STUDENTS TABLE

CREATE TABLE students (

    student_id INT AUTO_INCREMENT PRIMARY KEY,

    roll_number VARCHAR(30) NOT NULL UNIQUE,

    full_name VARCHAR(100) NOT NULL,

    university_email VARCHAR(150) UNIQUE,

    department VARCHAR(100) NOT NULL,

    degree_program VARCHAR(100) NOT NULL,

    semester TINYINT UNSIGNED NOT NULL,

    section VARCHAR(20),

    batch_session VARCHAR(30),

    password_hash VARCHAR(255) NOT NULL,

    account_status ENUM('Active', 'Inactive')
        DEFAULT 'Active',

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

) ENGINE=InnoDB;


-- 2. COURSES TABLE

CREATE TABLE courses (

    course_id INT AUTO_INCREMENT PRIMARY KEY,

    course_code VARCHAR(30) NOT NULL UNIQUE,

    course_name VARCHAR(150) NOT NULL,

    credit_hours TINYINT UNSIGNED

) ENGINE=InnoDB;


-- 3. STUDENT COURSES TABLE

CREATE TABLE student_courses (

    student_id INT NOT NULL,

    course_id INT NOT NULL,

    enrollment_date DATE,

    PRIMARY KEY (student_id, course_id),

    FOREIGN KEY (student_id)
        REFERENCES students(student_id)
        ON DELETE CASCADE,

    FOREIGN KEY (course_id)
        REFERENCES courses(course_id)
        ON DELETE CASCADE

) ENGINE=InnoDB;


-- 4. ADMINS TABLE

CREATE TABLE admins (

    admin_id INT AUTO_INCREMENT PRIMARY KEY,

    admin_username VARCHAR(50) NOT NULL UNIQUE,

    full_name VARCHAR(100) NOT NULL,

    email VARCHAR(150) UNIQUE,

    password_hash VARCHAR(255) NOT NULL,

    admin_role ENUM('Super Admin', 'Admin')
        DEFAULT 'Admin',

    account_status ENUM('Active', 'Inactive')
        DEFAULT 'Active',

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

) ENGINE=InnoDB;


-- 5. FAQS TABLE

CREATE TABLE faqs (

    faq_id INT AUTO_INCREMENT PRIMARY KEY,

    question VARCHAR(500) NOT NULL,

    keywords TEXT,

    answer TEXT NOT NULL,

    category VARCHAR(100),

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

) ENGINE=InnoDB;


-- 6. ANNOUNCEMENTS TABLE

CREATE TABLE announcements (

    announcement_id INT AUTO_INCREMENT PRIMARY KEY,

    title VARCHAR(200) NOT NULL,

    description TEXT NOT NULL,

    category VARCHAR(100),

    publish_date DATE,

    expiry_date DATE,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

) ENGINE=InnoDB;


-- 7. CHAT HISTORY TABLE

CREATE TABLE chat_history (

    chat_id BIGINT AUTO_INCREMENT PRIMARY KEY,

    student_id INT NOT NULL,

    user_question TEXT NOT NULL,

    bot_answer TEXT NOT NULL,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (student_id)
        REFERENCES students(student_id)
        ON DELETE CASCADE

) ENGINE=InnoDB;
USE university_helpdesk;

SHOW TABLES;