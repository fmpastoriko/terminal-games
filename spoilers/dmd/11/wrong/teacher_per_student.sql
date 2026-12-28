create table teacher_subject as select teacher, subject from lessons_raw;
create table student_teacher as select student, teacher from lessons_raw;
