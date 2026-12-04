#!/usr/bin/env python3
"""Turns the functional test suite of the bundle into a long-running process, for a one-off audit:

  - every request executed through BaseTestCase::executeGraphQLRequest() is preceded by a reset of
    the services tagged "kernel.reset" (what Kernel::boot() does for the next request of a kernel
    that is already booted),
  - every test client keeps its kernel between two requests (KernelBrowser::disableReboot()).

  long-running-patch.py path/to/tests/Functional/BaseTestCase.php     # patches the file in place
"""
import sys

path = sys.argv[1]
source = open(path).read()

marker = "        $request = new Request();\n        $request->query->set('query', $query);\n"
assert source.count(marker) == 1, 'executeGraphQLRequest() not found'
source = source.replace(marker, "        static::getContainer()->get('services_resetter')->reset(); // long-running audit\n" + marker)

anchor = "    protected function tearDown(): void\n"
assert source.count(anchor) == 1, 'tearDown() not found'
source = source.replace(anchor, """    protected static function createClient(array $options = [], array $server = []): KernelBrowser
    {
        $client = parent::createClient($options, $server);
        $client->disableReboot(); // long-running audit

        return $client;
    }

""" + anchor)
open(path, 'w').write(source)
print('patched', path)
