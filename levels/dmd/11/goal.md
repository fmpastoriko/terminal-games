Goal
  lessons_raw says which teacher a student has for each subject.
  A student has one teacher per subject, and a teacher gives one subject.
  The table is in third normal form, but a teacher's subject is still
  repeated for every student.
  Split it into two tables so that every teacher's subject is stored once:
    teacher_subject: teacher, subject
    student_teacher: student, teacher
  Joining them must give back exactly the rows of lessons_raw.

Terms you may need
  Boyce-Codd normal form, determinant, overlapping candidate keys,
  lossless join

Reading
  https://en.wikipedia.org/wiki/Boyce%E2%80%93Codd_normal_form
