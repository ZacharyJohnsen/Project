sig A {}
sig B {}

sig A {
    rel: A -> B
}

pred test {
    A.rel + ^A.rel
}
