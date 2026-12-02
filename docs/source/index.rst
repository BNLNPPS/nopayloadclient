.. nopayloadclient documentation master file

===================================
Nopayloadclient Documentation
===================================

**Nopayloadclient** is the C++ client library and command line tool for `Nopayloaddb <https://bnlnpps.github.io/nopayloaddb/>`_, the **Conditions Database (CDB)** reference implementation of the HEP Software Foundation (HSF). It inserts conditions payloads and finds the right payload file for a given global tag and point in time.

.. warning::
   This documentation is under development. Some sections may be incomplete or not working as expected. Please report any issues on GitHub.

.. note::
   **Quick Start**: Already have a Nopayloaddb instance running? Jump to the :doc:`quickstart` and insert your first payload in a few minutes.

What is Nopayloadclient?
========================

Nopayloadclient is the piece that experiment software talks to instead of calling the REST API directly:

**C++ Library**
   ``libnopayloadclient`` with a single entry point, the ``NoPayloadClient`` class

**Command Line Tool**
   ``cli_npc`` exposes the same operations to shells and scripts

**Payload File Handling**
   Copies payload files into a shared payload store and resolves them back to full paths on read

**Robust Access**
   Automatic retries on connection problems and a local cache for repeated queries

Core Concepts
=============

The client uses the same vocabulary as Nopayloaddb:

**Payload**
   A file with conditions data (calibration constants, alignment parameters, ...). It lives on a file system, not in the database.

**Payload Type**
   The category of a payload (e.g. ``BeamSpot``).

**Interval of Validity (IOV)**
   The range for which a payload is valid, expressed with a major and a minor number (e.g. run and lumi block).

**Global Tag**
   A named, consistent set of payloads. Every read or write happens in the context of one global tag.

See :doc:`concepts` for details.

How It Fits Together
====================

.. mermaid::

   graph TD
       A["Your Application<br/><small>C++ code or cli_npc</small>"]
       B["Nopayloadclient<br/><small>libnopayloadclient</small>"]
       C["Nopayloaddb<br/><small>REST API, metadata only</small>"]
       D["Payload Store<br/><small>Shared file system</small>"]

       A <--> B
       B <-->|HTTP + JSON| C
       B <-->|copy / resolve files| D

       classDef client fill:#e1f5fe,stroke:#0277bd,stroke-width:2px
       classDef api fill:#1565c0,stroke:#0d47a1,stroke-width:3px,color:#fff
       classDef database fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px
       classDef storage fill:#f1f8e9,stroke:#388e3c,stroke-width:2px

       class A client
       class B api
       class C database
       class D storage

The database only stores **where** a payload is and **when** it is valid. The client copies the file to the payload store on insert and returns its full path on lookup.

Getting Started
===============

.. grid:: 1 2 2 2
   :gutter: 3

   .. grid-item-card:: Installation
      :link: installation
      :link-type: doc

      Build and install the library and ``cli_npc`` with CMake.

      | **Time:** 5 minutes
      | **Requirements:** C++17 compiler, CMake, libcurl

   .. grid-item-card:: Quick Start
      :link: quickstart
      :link-type: doc

      Create a global tag, insert a payload and read it back.

      | **Time:** 5 minutes
      | **Requirements:** A running Nopayloaddb

   .. grid-item-card:: Configuration
      :link: configuration
      :link-type: doc

      Point the client to your database and payload directories.

      | **Time:** 5 minutes
      | **Requirements:** A JSON file

   .. grid-item-card:: Usage Guide
      :link: usage
      :link-type: doc

      Common workflows, side by side for the command line and C++.

      | **Time:** 15 minutes
      | **Requirements:** A working installation

Documentation Structure
=======================

This documentation is organized into several sections:

.. toctree::
   :maxdepth: 2
   :caption: Getting Started

   installation
   quickstart

.. toctree::
   :maxdepth: 2
   :caption: User Guide

   concepts
   configuration
   usage
   troubleshooting

.. toctree::
   :maxdepth: 2
   :caption: Reference

   cli
   cpp_api

.. toctree::
   :maxdepth: 2
   :caption: Development

   development

Quick Reference
===============

**Command Line**

.. code-block:: bash

   export NOPAYLOADCLIENT_CONF=/path/to/config.json

   cli_npc checkConnection
   cli_npc createGlobalTag example_gt
   cli_npc createPayloadType example_pt
   cli_npc insertPayload example_gt example_pt /tmp/calib_v1.dat 7 0
   cli_npc getUrlDict example_gt 11 0

**C++**

.. code-block:: cpp

   #include <nlohmann/json.hpp>
   #include <nopayloadclient/nopayloadclient.hpp>

   nopayloadclient::NoPayloadClient client("example_gt");
   client.insertPayload("example_pt", "/tmp/calib_v1.dat", 7, 0);
   nlohmann::json resp = client.getUrlDict(11, 0);
   // {"code": 0, "msg": {"example_pt": "/path/to/payload/file"}}

For all commands and methods, see :doc:`cli` and :doc:`cpp_api`.

Community & Support
====================

**Getting Help**

- **Documentation**: Start with the :doc:`usage` and :doc:`troubleshooting` pages
- **Issues**: Report bugs or request features on `GitHub Issues <https://github.com/BNLNPPS/nopayloadclient/issues>`_
- **Discussions**: Join the conversation in the `HEP Software Foundation activities <https://hepsoftwarefoundation.org>`_

**Contributing**

Nopayloadclient is an open-source project welcoming contributions. See the :doc:`development` guide for details.

**License**

See the `LICENSE <https://github.com/BNLNPPS/nopayloadclient/blob/main/LICENSE>`_.

Acknowledgments
===============

Nopayloadclient is developed and maintained by the `HEP Software Foundation <https://hepsoftwarefoundation.org/>`_ community, with contributions from researchers and engineers across the high-energy physics community.
