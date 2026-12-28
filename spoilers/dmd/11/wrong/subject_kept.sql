create table teacher_subject as select distinct teacher, subject from lessons_raw;
create table student_teacher as select student, teacher, subject from lessons_raw;
