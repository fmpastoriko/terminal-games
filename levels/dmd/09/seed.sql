create table teacher as
select * from (values (1, 'Ines Park'), (2, 'Omar Diaz'), (3, 'Lena Fox'), (4, 'Hugo Lind')) as t(teacher_id, teacher_name);
create table course as
select * from (values (10, 'Pottery', 1), (11, 'Sailing', 2), (12, 'Chess', 1), (13, 'Baking', null), (14, 'Archery', 3)) as t(course_id, course_name, teacher_id);
create table student as
select * from (values (1, 'Ada Moss'), (2, 'Ben Hale'), (3, 'Cleo Ward'), (4, 'Dan Reed'), (5, 'Eva Stone')) as t(student_id, student_name);
create table enrolment as
select * from (values (1, 10, date '2026-01-05'), (1, 12, date '2026-01-06'), (2, 10, date '2026-01-06'), (3, 11, date '2026-01-08'), (3, 13, date '2026-01-09'), (4, 12, date '2026-01-09'), (5, 13, date '2026-01-12'), (5, 10, date '2026-01-12')) as t(student_id, course_id, enrolled_on);
create table certificate as
select * from (values (100, 1, 10, 'pass'), (101, 2, 10, 'merit'), (102, 3, 11, 'pass'), (103, 5, 13, 'merit')) as t(certificate_id, student_id, course_id, result);
