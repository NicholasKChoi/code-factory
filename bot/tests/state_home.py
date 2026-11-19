import os
import shutil
import tempfile
import unittest
from unittest import mock


def isolate():
    state = tempfile.mkdtemp()
    unittest.addModuleCleanup(shutil.rmtree, state)
    env = mock.patch.dict(os.environ, {"XDG_STATE_HOME": state})
    env.start()
    unittest.addModuleCleanup(env.stop)
