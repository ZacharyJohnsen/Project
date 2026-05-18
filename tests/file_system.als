sig File {}
sig Dir {}

sig Dir {
    contains: Dir -> File
}

pred show {
    Dir.contains
}
