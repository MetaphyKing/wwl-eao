"""Abstract Syntax Tree (AST) static analysis module for detecting lazy placeholder code."""

import ast
from typing import List, Tuple


def _is_interface_decorator(dec_node: ast.AST) -> bool:
    """Checks if a decorator denotes an abstract interface or typing overload."""
    if isinstance(dec_node, ast.Name):
        return dec_node.id in {"abstractmethod", "overload"}
    if isinstance(dec_node, ast.Attribute):
        return dec_node.attr in {"abstractmethod", "overload"}
    if isinstance(dec_node, ast.Call):
        return _is_interface_decorator(dec_node.func)
    return False


def _is_not_implemented_raise(stmt: ast.AST) -> bool:
    """Checks if a statement is a bare or called 'raise NotImplementedError'."""
    if not isinstance(stmt, ast.Raise):
        return False
    exc = stmt.exc
    if isinstance(exc, ast.Name) and exc.id == "NotImplementedError":
        return True
    if isinstance(exc, ast.Call):
        if isinstance(exc.func, ast.Name) and exc.func.id == "NotImplementedError":
            return True
        if isinstance(exc.func, ast.Attribute) and exc.func.attr == "NotImplementedError":
            return True
    return False


class AntiLazyVisitor(ast.NodeVisitor):
    """AST visitor that detects placeholder functions, pass stubs, and empty bodies."""

    def __init__(self):
        self.lazy_nodes: List[Tuple[str, int, str]] = []

    def visit_FunctionDef(self, node: ast.FunctionDef):
        self._check_function(node)
        self.generic_visit(node)

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef):
        self._check_function(node)
        self.generic_visit(node)

    def _check_function(self, node: ast.FunctionDef | ast.AsyncFunctionDef):
        # Exemption: Do not flag abstract methods or typing overloads as lazy stubs
        if any(_is_interface_decorator(dec) for dec in node.decorator_list):
            return

        name = node.name
        lineno = node.lineno
        body = node.body

        # Filter out docstrings (ast.Expr containing a string Constant)
        real_stmts = [
            stmt for stmt in body
            if not (
                isinstance(stmt, ast.Expr) and
                isinstance(getattr(stmt, "value", None), ast.Constant) and
                isinstance(stmt.value.value, str)
            )
        ]

        # Case 1: Function body is completely empty or docstring-only
        if len(real_stmts) == 0:
            self.lazy_nodes.append((name, lineno, "Function body is empty (docstring only)"))
            return

        # Case 2: Function body consists only of a 'pass' statement
        if len(real_stmts) == 1 and isinstance(real_stmts[0], ast.Pass):
            self.lazy_nodes.append((name, lineno, "Trivial pass stub body"))
            return

        # Case 3: Function body consists only of Ellipsis (...)
        if len(real_stmts) == 1 and isinstance(real_stmts[0], ast.Expr):
            val = getattr(real_stmts[0], "value", None)
            if isinstance(val, ast.Constant) and val.value is Ellipsis:
                self.lazy_nodes.append((name, lineno, "Trivial ellipsis (...) stub body"))
                return

        # Case 4: Function body consists only of 'raise NotImplementedError'
        if len(real_stmts) == 1 and _is_not_implemented_raise(real_stmts[0]):
            self.lazy_nodes.append((name, lineno, "Trivial NotImplementedError stub body"))
            return


def check_code_for_lazy_stubs(source_code: str, filename: str = "<unknown>") -> List[str]:
    """Parses Python source code and returns a list of diagnostic descriptions for lazy stubs."""
    errors = []
    try:
        tree = ast.parse(source_code, filename=filename)
    except SyntaxError as e:
        return [f"Syntax error at line {e.lineno}: {e.msg}"]

    visitor = AntiLazyVisitor()
    visitor.visit(tree)

    for name, lineno, reason in visitor.lazy_nodes:
        errors.append(f"Lazy code defect in '{name}' at line {lineno}: {reason}")

    return errors
