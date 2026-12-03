create table  student_staging (
    hours_studied NUMBER ,
    attendance NUMBER ,
    parental_involvement VARCHAR2(50) ,
    access_to_resources VARCHAR2(50),
    extracurricular_activities VARCHAR2(50),
    sleep_hours NUMBER,
    previous_scores NUMBER,
    motivation_level VARCHAR2(50),
    internet_access VARCHAR2(50),
    tutoring_sessions NUMBER,
    family_income VARCHAR2(50),
    teacher_quality VARCHAR2(50),
    school_type VARCHAR2(50),
    peer_influence VARCHAR2(50),
    physical_activity NUMBER,
    learning_disabilities VARCHAR2(50),
    parental_education_level VARCHAR2(50),
    distance_from_home VARCHAR2(50),
    gender VARCHAR2(50),
    exam_score NUMBER,
    risk_zone VARCHAR2(20)
);

commit;

select * from student_staging;

TRUNCATE TABLE student_staging;