import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch
from sqlguard import main, scan_sql


class TestSqlGuard(unittest.TestCase):
    def test_catches_risky_statements_and_allows_safe_update(self):
        sql = """
        -- safe comment DROP TABLE ignored
        DELETE FROM users;
        UPDATE accounts SET active = 1 WHERE id = 5;
        UPDATE accounts SET active = 0;
        ALTER TABLE orders ADD COLUMN code TEXT NOT NULL;
        """
        codes = [f[1] for f in scan_sql(sql)]
        self.assertIn("DELETE_NO_WHERE", codes)
        self.assertEqual(codes.count("UPDATE_NO_WHERE"), 1)
        self.assertIn("NOT_NULL_NO_DEFAULT", codes)
        self.assertNotIn("DROP_OBJECT", codes)

    def test_ignores_block_comments_and_string_literals_preserving_lines(self):
        sql = """/*
        DROP TABLE fake_table;
        DELETE FROM fake;
        */
        INSERT INTO logs(msg) VALUES ('TRUNCATE TABLE logs; WHERE');
        UPDATE users SET note = 'not a where clause'
        """
        findings = scan_sql(sql)
        self.assertEqual([(f[1], f[2]) for f in findings], [("UPDATE_NO_WHERE", 6)])

    def test_catches_drop_truncate_alter_type_drop_col_and_default_allowed(self):
        sql = """
        DROP TABLE legacy;
        TRUNCATE sessions;
        ALTER TABLE items ADD COLUMN status TEXT NOT NULL DEFAULT 'ok';
        ALTER TABLE items ALTER COLUMN price TYPE BIGINT;
        ALTER TABLE items DROP COLUMN old_col;
        """
        codes = [f[1] for f in scan_sql(sql)]
        self.assertEqual(codes, ["DROP_OBJECT", "TRUNCATE", "ALTER_TYPE", "DROP_COLUMN"])

    def test_directory_scan_strict_and_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "001.sql"
            p.write_text("ALTER TABLE t ADD COLUMN x INT NOT NULL;\n", encoding="utf-8")
            buf = io.StringIO()
            with redirect_stdout(buf):
                code_warn_only = main([tmp, "--json"])
            self.assertEqual(code_warn_only, 0)
            data = json.loads(buf.getvalue())
            self.assertEqual(data["warnings"], 1)

            with redirect_stdout(io.StringIO()):
                code_strict = main([tmp, "--strict"])
            self.assertEqual(code_strict, 1)

    def test_stdin_mode(self):
        with patch("sys.stdin", io.StringIO("SELECT 1;\n")), redirect_stdout(io.StringIO()):
            self.assertEqual(main(["--stdin"]), 0)


if __name__ == "__main__":
    unittest.main()
