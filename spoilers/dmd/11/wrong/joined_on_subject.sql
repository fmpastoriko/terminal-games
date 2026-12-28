create table teacher_subject as select distinct teacher, subject from lessons_raw;
create table student_teacher as select distinct l.student, t.teacher from lessons_raw l join teacher_subject t using (subject);
