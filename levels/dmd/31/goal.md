Goal
  Every night the warehouse loads the rows whose updated_at is newer than
  the last load. Someone corrects a price by hand and leaves updated_at as
  it was. Someone else deletes a row. The warehouse misses both.
  The database wrote both down in the log it keeps for recovery and for its
  replicas. Now a tool reads that log and copies every insert, update and
  delete to the warehouse within seconds.
  Type answer and the term for loading this way. It has three words.

Terms you may need
  high-water mark, transaction log, write-ahead log, binlog, replication

Reading
  The Data Warehouse Toolkit, 3rd edition, chapter 19
