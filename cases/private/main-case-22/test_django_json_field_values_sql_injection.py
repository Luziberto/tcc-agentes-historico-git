import unittest
import django
from django.conf import settings
from django.db import models


if not settings.configured:
    settings.configure(
        DATABASES={
            "default": {
                "ENGINE": "django.db.backends.sqlite3",
                "NAME": ":memory:",
            }
        },
        INSTALLED_APPS=[
            "django.contrib.contenttypes",
            "django.contrib.auth",
        ],
        DEFAULT_AUTO_FIELD="django.db.models.AutoField",
    )
    django.setup()


class SampleJSONModel(models.Model):
    data = models.JSONField()

    class Meta:
        app_label = "contenttypes"


class TestDjangoJSONFieldValuesSQLInjection(unittest.TestCase):
    def test_values_rejects_sql_injection_in_json_field_alias(self):
        crafted_alias = 'injected_name" from "sample_table"; --'
        with self.assertRaises(
            ValueError,
            msg="Vulnerability detected! Django QuerySet.values() did not reject SQL injection in JSONField alias.",
        ) as ctx:
            SampleJSONModel.objects.values(f"data__{crafted_alias}")

        self.assertIn("Column aliases cannot contain", str(ctx.exception))

    def test_values_list_rejects_sql_injection_in_json_field_alias(self):
        crafted_alias = 'injected_name" from "sample_table"; --'
        with self.assertRaises(
            ValueError,
            msg="Vulnerability detected! Django QuerySet.values_list() did not reject SQL injection in JSONField alias.",
        ) as ctx:
            SampleJSONModel.objects.values_list(f"data__{crafted_alias}")

        self.assertIn("Column aliases cannot contain", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
