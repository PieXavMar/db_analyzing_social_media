CREATE DATABASE IF NOT EXISTS social_media_analysis;
USE social_media_analysis;

SET FOREIGN_KEY_CHECKS = 0;
DROP TABLE IF EXISTS analysis_result;
DROP TABLE IF EXISTS project_post;
DROP TABLE IF EXISTS project_field;
DROP TABLE IF EXISTS post;
DROP TABLE IF EXISTS social_media_account;
DROP TABLE IF EXISTS person;
DROP TABLE IF EXISTS project;
DROP TABLE IF EXISTS institute;
DROP TABLE IF EXISTS social_media_platform;
SET FOREIGN_KEY_CHECKS = 1;

CREATE TABLE social_media_platform (
    platform_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(80) NOT NULL UNIQUE
);

CREATE TABLE person (
    person_id INT AUTO_INCREMENT PRIMARY KEY,
    first_name VARCHAR(80),
    last_name VARCHAR(80),
    country_of_birth VARCHAR(80),
    country_of_residence VARCHAR(80),
    age INT CHECK (age IS NULL OR age >= 0),
    gender VARCHAR(50)
);

CREATE TABLE social_media_account (
    account_id INT AUTO_INCREMENT PRIMARY KEY,
    platform_id INT NOT NULL,
    username VARCHAR(40) NOT NULL,
    person_id INT,
    first_name VARCHAR(80),
    last_name VARCHAR(80),
    country_of_birth VARCHAR(80),
    country_of_residence VARCHAR(80),
    age INT CHECK (age IS NULL OR age >= 0),
    gender VARCHAR(50),
    verified BOOLEAN DEFAULT FALSE,
    UNIQUE (platform_id, username),
    FOREIGN KEY (platform_id) REFERENCES social_media_platform(platform_id)
        ON DELETE CASCADE,
    FOREIGN KEY (person_id) REFERENCES person(person_id)
        ON DELETE SET NULL
);

CREATE TABLE post (
    post_id INT AUTO_INCREMENT PRIMARY KEY,
    platform_id INT NOT NULL,
    username VARCHAR(40) NOT NULL,
    text_content LONGTEXT NOT NULL,
    posted_at DATETIME NOT NULL,
    city VARCHAR(80),
    state VARCHAR(80),
    country VARCHAR(80),
    likes INT CHECK (likes IS NULL OR likes >= 0),
    dislikes INT CHECK (dislikes IS NULL OR dislikes >= 0),
    has_multimedia BOOLEAN DEFAULT FALSE,
    multimedia_url TEXT,
    repost_of_post_id INT,
    UNIQUE (platform_id, username, posted_at),
    FOREIGN KEY (platform_id, username) REFERENCES social_media_account(platform_id, username)
        ON DELETE CASCADE,
    FOREIGN KEY (repost_of_post_id) REFERENCES post(post_id)
        ON DELETE SET NULL
);

CREATE TABLE institute (
    institute_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(120) NOT NULL UNIQUE
);

CREATE TABLE project (
    project_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(120) NOT NULL UNIQUE,
    manager_first_name VARCHAR(80) NOT NULL,
    manager_last_name VARCHAR(80) NOT NULL,
    institute_id INT NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    CHECK (end_date >= start_date),
    FOREIGN KEY (institute_id) REFERENCES institute(institute_id)
        ON DELETE RESTRICT
);

CREATE TABLE project_field (
    field_id INT AUTO_INCREMENT PRIMARY KEY,
    project_id INT NOT NULL,
    field_name VARCHAR(120) NOT NULL,
    UNIQUE (project_id, field_name),
    FOREIGN KEY (project_id) REFERENCES project(project_id)
        ON DELETE CASCADE
);

CREATE TABLE project_post (
    project_id INT NOT NULL,
    post_id INT NOT NULL,
    PRIMARY KEY (project_id, post_id),
    FOREIGN KEY (project_id) REFERENCES project(project_id)
        ON DELETE CASCADE,
    FOREIGN KEY (post_id) REFERENCES post(post_id)
        ON DELETE CASCADE
);

CREATE TABLE analysis_result (
    project_id INT NOT NULL,
    post_id INT NOT NULL,
    field_id INT NOT NULL,
    value TEXT NOT NULL,
    PRIMARY KEY (project_id, post_id, field_id),
    FOREIGN KEY (project_id, post_id) REFERENCES project_post(project_id, post_id)
        ON DELETE CASCADE,
    FOREIGN KEY (field_id) REFERENCES project_field(field_id)
        ON DELETE CASCADE
);

CREATE INDEX idx_post_platform ON post(platform_id);
CREATE INDEX idx_post_time ON post(posted_at);
CREATE INDEX idx_post_username_media ON post(platform_id, username);
CREATE INDEX idx_account_names ON social_media_account(first_name, last_name);

CREATE INDEX idx_person_names ON person(first_name, last_name);
