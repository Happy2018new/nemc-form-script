# -*- coding: utf-8 -*-
from __future__ import division

TYPE_CHECKING = False
if TYPE_CHECKING:
    from typing import Any

import json
from collections import OrderedDict

TEXT_TYPE = type(u"")


def native_str(value):  # type: (Any) -> Any
    """
    native_str 将 Python 2 中的 unicode 字符串
    以 UTF-8 的形式编码为 str 类型的字符串

    Args:
        value (Any): 给定的对象

    Returns:
        Any:
            如果 value 是 Python 2 中的 unicode 字符串，
            则返回编码所得的字符串，否则返回 value 本身
    """
    if TEXT_TYPE is not str and isinstance(value, TEXT_TYPE):
        return value.encode("utf-8")
    return value


def unicode_text(value):  # type: (Any) -> Any
    """
    unicode_text 将以 UTF-8 编码的字节串解码为 Unicode 字符串，
    以便按字符计算字符串的长度或截取子字符串

    Args:
        value (Any): 给定的对象

    Raises:
        UnicodeDecodeError:
            如果给定的字节串不是以 UTF-8 编码的，
            则抛出相应的错误

    Returns:
        Any:
            如果 value 是字节串，则返回解码所得的字符串，
            否则返回 value 本身
    """
    if isinstance(value, bytes):
        return value.decode("utf-8")
    return value


def native_data(
    value, active=None, in_place=False
):  # type: (Any, set[int] | None, bool) -> Any
    """
    native_data 将字典、列表和元组中的字符串转换为 str 类型。
    对于字典，其键和值都会得到相应的处理。
    如果当前使用的是 Python 3，则直接返回给定的对象

    Args:
        value (Any):
            欲处理的对象
        active (set[int] | None, optional):
            当前递归路径上各容器的 ID 集合，
            用于检查循环引用。默认值为 None
        in_place (bool, optional):
            是否就地修改给定的字典和列表。
            当需要将修改写回原始对象时，应将其置为真。
            默认值为 False

    Raises:
        ValueError:
            如果递归过程中发现循环引用，则抛出相应的错误

    Returns:
        Any: 处理后所得的对象
    """
    if TEXT_TYPE is str or type(value) not in (dict, OrderedDict, list, tuple):
        return native_str(value)

    if active is None:
        active = set()
    if id(value) in active:
        raise ValueError("Circular reference detected")
    active.add(id(value))
    try:
        if isinstance(value, dict):
            if in_place and not any(isinstance(key, TEXT_TYPE) for key in value):
                for key in value:
                    value[key] = native_data(value[key], active, in_place)
                return value

            result = OrderedDict() if isinstance(value, OrderedDict) else {}
            for key, item in value.items():
                result[native_str(key)] = native_data(item, active, in_place)
            if in_place:
                value.clear()
                value.update(result)
                return value
            return result

        items = [native_data(item, active, in_place) for item in value]
        if isinstance(value, tuple):
            return tuple(items)
        if in_place:
            value[:] = items
            return value
        return items
    finally:
        active.remove(id(value))


def utf8_bytes(value):  # type: (str | bytes) -> bytes
    """
    utf8_bytes 返回给定字符串的 UTF-8 字节表示。
    如果给定的字符串已经是字节串，则直接返回该字节串

    Args:
        value (str | bytes): 给定的字符串或字节串

    Returns:
        bytes: 给定字符串的 UTF-8 字节表示
    """
    if isinstance(value, bytes):
        return value
    return value.encode("utf-8")


def quote_string(value):  # type: (str) -> str
    """
    quote_string 将给定的字符串以 JSON 的格式编码，
    并保留其中的非 ASCII 字符

    Args:
        value (str): 待编码的字符串

    Returns:
        str: 编码后带有双引号的字符串
    """
    return native_str(json.dumps(value, ensure_ascii=False))


def error_message(error):  # type: (Exception) -> str
    """
    error_message 取得给定错误的字符串表示。
    如果在 Python 2 中直接调用 str 时发生编码错误，
    则先取得该错误的 Unicode 表示，再将其编码为 UTF-8

    Args:
        error (Exception): 给定的错误

    Returns:
        str: 给定错误的字符串表示
    """
    try:
        return str(error)
    except UnicodeEncodeError:
        return native_str(TEXT_TYPE(error))
