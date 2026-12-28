Goal
  posts_raw keeps all tags of a post in one text column.
  Split it into three tables:
    post: post_id, title
    tag: tag_id, tag_name
    post_tag: post_id, tag_id
  Every tag has one row and a name without spaces around it.
  A post has the same tag at most once. No post may get lost.

Terms you may need
  first normal form, atomic value, many-to-many relationship,
  junction table

Reading
  https://en.wikipedia.org/wiki/First_normal_form
