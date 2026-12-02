.. _configuration:

Configuration
=============

The client is configured with a single JSON file. It is read once, when a
``NoPayloadClient`` object is created or ``cli_npc`` starts.

Selecting the Configuration File
--------------------------------

.. code-block:: bash

   export NOPAYLOADCLIENT_CONF=/path/to/config.json

If the variable is not set, the client prints a notice and uses ``config/default.json``
from the source directory it was built from.

To see the configuration that is actually in use:

.. code-block:: bash

   cli_npc getConfDict

Example File
------------

This is ``config/default.json``, a setup for a database running on the local machine:

.. code-block:: json

   {
     "base_url": "localhost:8000",
     "api_res": "/api/cdb_rest/",
     "write_dir": "/tmp/remote_pl_store/",
     "read_dir_list": ["/tmp/remote_pl_store/", "/cvmfs/place/holder/"],
     "n_retries": 5,
     "retry_sleep_mean": 30,
     "cache_life_time": 10,
     "cache_max_mb": 1,
     "print_time_stamps": false,
     "use_fake_backend": false,
     "logger": "terminal",
     "log_level": "INFO"
   }

More examples for specific sites are in the ``config/`` directory of the repository.

.. warning::
   **All twelve parameters are mandatory.** If one is missing, or the file does not exist,
   the program exits immediately with an error message. The file must be strict JSON,
   comments are not allowed.

Parameter Reference
-------------------

.. list-table::
   :widths: 24 14 62
   :header-rows: 1

   * - Parameter
     - Type
     - Description
   * - ``base_url``
     - string
     - Host and port of the Nopayloaddb service, without ``http://``
   * - ``api_res``
     - string
     - Path of the REST API on that host, normally ``/api/cdb_rest/``
   * - ``write_dir``
     - string
     - Directory that inserted payload files are copied to
   * - ``read_dir_list``
     - list of strings
     - Directories searched for payload files on lookup, in this order
   * - ``n_retries``
     - integer
     - Number of attempts for each request before giving up
   * - ``retry_sleep_mean``
     - integer
     - Mean waiting time in seconds between two attempts
   * - ``cache_life_time``
     - integer
     - Seconds a cached response stays valid, ``-1`` for no expiry
   * - ``cache_max_mb``
     - integer
     - Approximate maximum size of the cache in MB, ``-1`` for no limit
   * - ``print_time_stamps``
     - boolean
     - Required, but currently without effect
   * - ``use_fake_backend``
     - boolean
     - Answer from a built-in example database instead of a real service
   * - ``logger``
     - string
     - Where log messages go: ``terminal`` or ``syslog``
   * - ``log_level``
     - string
     - ``DEBUG``, ``INFO``, ``WARNING`` or ``ERROR``

Database Connection
-------------------

``base_url`` and ``api_res`` are joined to the address of the REST API. With the example
above, requests go to ``http://localhost:8000/api/cdb_rest/``.

- The client always uses plain ``http://``. Do not put a scheme into ``base_url``.
- ``api_res`` must start and end with ``/``.


Payload Directories
-------------------

``write_dir``
   Target of ``insertPayload``. The directory **must exist** and be writable, subdirectories
   are created as needed. It is not accessed by read operations.

``read_dir_list``
   Searched in order on lookup. The first directory that contains the payload file defines
   the returned path. List several directories if the same payloads are available in
   different places, e.g. a fast local copy before a network file system.

.. code-block:: json

   {
     "write_dir": "/shared/cdb/payloads/",
     "read_dir_list": ["/local/cache/payloads/", "/shared/cdb/payloads/"]
   }

.. warning::
   Every directory must end with ``/``. The client appends the relative payload path
   directly to these strings.

In the simplest setup, ``write_dir`` is the only entry of ``read_dir_list``. The layout
inside the directories is explained in :doc:`concepts`.

.. _config-retries:

Retries and Timeouts
--------------------

A request is repeated when the service cannot be reached or answers with an HTTP status of
500 or above.

- ``n_retries`` is the total number of attempts.
- Between two attempts the client sleeps for a random time between 1 and
  ``2 * retry_sleep_mean`` seconds.
- After the last failed attempt the operation returns error code ``3``.

With the default values (5 attempts, 30 s mean) a database that refuses connections or
keeps failing is reported after about 2 minutes on average, 4 minutes at most.

Each attempt is additionally limited by fixed timeouts: 5 minutes to connect and 30 minutes
for the whole request.

.. warning::
   Nopayloaddb also answers with status 500 to requests it **refuses**, e.g. deleting a
   locked global tag. The client cannot tell this apart from a server problem and retries
   as well, so such errors are reported with the same delay.

.. tip::
   For interactive work and tests use small values, e.g. ``"n_retries": 1``. For production
   jobs keep larger values to survive short service interruptions.

.. _config-cache:

Cache
-----

Each client object keeps the answers to its read requests in memory, so repeated lookups
do not contact the database again.

- An entry expires after ``cache_life_time`` seconds.
- When the cache grows beyond ``cache_max_mb``, the oldest entries are dropped.
- Any write operation through the same client empties the cache.
- ``clearCache()`` empties it on request (C++ only).

.. note::
   Changes made by **someone else** become visible after at most ``cache_life_time`` seconds.
   The cache is not shared between processes, every ``cli_npc`` call starts with an empty one.

Logging
-------

``logger``
   ``terminal`` prints messages to standard output as ``[LEVEL] message``. ``syslog`` sends
   them to the system log under the name ``nopayloadclient``.

``log_level``
   Lowest level that is printed by the ``terminal`` logger. With ``syslog``, filtering is
   left to the system log configuration.

.. tip::
   When parsing the output of ``cli_npc`` in scripts, use ``"logger": "syslog"`` to keep log
   messages out of standard output.

.. _fake-backend:

Next Steps
----------

- :doc:`usage` for the operations in practice