"""Canonical taxonomy matching, independent of UI and HTTP frameworks."""
import re
import unicodedata
from functools import lru_cache
from src.runtime import load_json


class CategoryError(ValueError):
    def __init__(self, value, message, matches=()):
        super().__init__(message)
        self.value = value
        self.matches = tuple(matches)


class UnknownCategoryError(CategoryError):
    pass


class AmbiguousCategoryError(CategoryError):
    pass


def category_key(value):
    return unicodedata.normalize("NFKC", str(value or "")).strip().casefold()


def flexible_category_key(value):
    return re.sub(r"[\s_\-\u2010-\u2015\u2212]+", "", category_key(value))


class CategoryNormalizer:
    """Separate taxonomy instance also permits testing future label collisions."""
    def __init__(self, categories):
        self.categories = tuple(categories)
        self.exact = {}
        self.flexible = {}
        for category in self.categories:
            for lookup, key in [(self.exact, category_key(category)),
                                (self.flexible, flexible_category_key(category))]:
                if category not in lookup.setdefault(key, []):
                    lookup[key].append(category)

    def normalize(self, value):
        if isinstance(value, str) and value in self.categories:
            return value
        matches = self.exact.get(category_key(value), [])
        if not matches:
            matches = self.flexible.get(flexible_category_key(value), [])
        if len(matches) == 1:
            return matches[0]
        if matches:
            raise AmbiguousCategoryError(value, "Ambiguous product category.", matches)
        raise UnknownCategoryError(value, "Unsupported product category.")


@lru_cache(maxsize=1)
def load_categories():
    return tuple(load_json("product_classification/classification_config.json")["classes"])


@lru_cache(maxsize=1)
def get_normalizer():
    return CategoryNormalizer(load_categories())


def normalize_category(value):
    return get_normalizer().normalize(value)


def load_category_lookup():
    normalizer = get_normalizer()
    # Return copies so diagnostic callers cannot corrupt shared normalization.
    return ({k: list(v) for k, v in normalizer.exact.items()},
            {k: list(v) for k, v in normalizer.flexible.items()})
