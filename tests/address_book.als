sig Person {}
sig Address {}

sig Person {
    addr: Person -> Address
}

pred show {
    Person + Address
}
