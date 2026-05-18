sig Node {}

sig Node {
    edge: Node -> Node
}

pred show {
    ^Node.edge
}
