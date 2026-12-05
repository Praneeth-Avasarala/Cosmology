# Global Landscape of Astronomical Science Platforms : Useful for Cloud-based "bring-your-code-to-the-data" Workflows  

**There are roughly a dozen major cloud-based astronomical Science Platforms globally, built around the same core model: co-locating Jupyter notebooks, SQL/TAP databases, and containerized compute with direct zero-egress access to multiple petabyte-scale survey archives.** Each major observatory or space agency operates its own platform tied to the data it produces.


|Platform|Operator|Primary Datasets & Cosmology Relevance|Compute & Storage Highlights|Access Policy|
|---|---|---|---|---|
|**[SciServer](https://heasarc.gsfc.nasa.gov/docs/sciserver/)**|Johns Hopkins University (IDIES) + NASA HEASARC|**SDSS / eBOSS**, NASA HEASARC (Chandra, Fermi, NICER), Millennium & Indra simulations|Shared interactive containers; up to **32 cores / 240 GB RAM** batch jobs; **10 GB** default persistent storage|Open worldwide via free registration|
|**[ESA Datalabs](https://datalabs.esa.int/)**|European Space Agency (ESA)|**Euclid** (Q1, Q2, ERO weak lensing & galaxy clustering), Gaia DR3, Planck, XMM-Newton, JWST/HST|**32 GB RAM** (2 cores) per instance; **100 GB** personal storage; direct mounted Euclid volumes|Open via free self-registration (proprietary data restricted to consortium)|
|**[NOIRLab Astro Data Lab](https://datalab.noirlab.edu/)**|NSF NOIRLab|**DESI** (EDR & DR1), **DES DR1/DR2**, Legacy Surveys, Gaia DR3, NSC|**3–9 GB RAM** (cloud tiers); **~1 TB** VOSpace file storage; **~250 GB** personal PostgreSQL (`MyDB`)|Open worldwide via free registration|
|**[Rubin Science Platform (RSP)](https://rsp.lsst.io/)**|Vera C. Rubin Observatory (NSF / DOE)|**Rubin / LSST** (10-year optical survey for dark energy, weak lensing, supernovae, transients)|**16–32 GB RAM** (4 cores) default notebooks; **35–40 GB** personal storage; batch & GPU allocations via proposals|Restricted to LSST data-rights holders (US, Chile, & in-kind international partners)|
|**CANFAR Science Platform**|Canadian Astronomy Data Centre (CADC)|JWST, ALMA, Gemini, CFHT, VLASS, and Canadian Rubin/Euclid mirror products|Kubernetes container orchestration (Jupyter, CARTA, X11 desktops); scalable group storage & compute|Open registration (group allocations via Canadian/collaborator projects)|
|**[MAST / TIKE](https://archive.stsci.edu/)**|Space Telescope Science Institute (STScI / NASA)|**JWST**, **Hubble (HST)**, **Roman** (upcoming dark energy space telescope), TESS, Kepler|AWS cloud-hosted JupyterHub environments co-located with S3 archive buckets|Open registration (proprietary periods apply to new observations)|
|**[NERSC (Science Gateways)](https://www.nersc.gov/)**|U.S. Dept. of Energy (Berkeley Lab)|**DESI** full production releases, **DESC** (Rubin Dark Energy Science Collaboration), CMB-S4, AbacusSummit mocks|Full supercomputing HPC (Perlmutter CPU/GPU nodes) + JupyterHub portal|Restricted to DOE-funded project allocations (e.g., DESI/DESC members)|


- **Open to anyone right now:** **[Astro Data Lab](https://datalab.noirlab.edu/)**, **[SciServer](https://heasarc.gsfc.nasa.gov/docs/sciserver/)**, **[ESA Datalabs](https://datalabs.esa.int/)**, and **[MAST](https://archive.stsci.edu/)** let you sign up for free and immediately analyze public releases (including DESI DR1, DES DR2, Euclid Q1/Q2, and SDSS).
- **Gated by collaboration/data rights:** **Rubin Science Platform** and **NERSC** require institutional data rights or collaboration membership (such as LSST DESC or DESI) to access proprietary data and heavy compute.
    
- **The "Hub-and-Spoke" Workflow:** Because every platform exposes Python APIs (`astroquery`, `pyvo`, `datalab`, `sparclclient`), you don't have to pick just one. You can use **ESA Datalabs** or **Astro Data Lab** to run heavy SQL/ADQL filters close to the raw survey disks, and pull only the reduced summary tables into whichever container has the setup you prefer.

# Cosmology Hub-and-Spoke Workflow (Recommended for Big Data Analysis workflows) : 

## Why 

A hub-and-spoke workflow eliminates the three biggest bottlenecks of a pure hub-only workflow: massive network downloads, local storage exhaustion, and redundant data engineering.

In a **hub-only workflow**, your central machine (or single cloud container) has to pull raw survey catalogs and FITS files over the internet, store them locally, and run heavy table joins in its own RAM/CPU. Moving to hub-and-spoke fixes this in four concrete ways:

1. Eliminates Multi-Terabyte Downloads & Bandwidth Bottlenecks

	- **Hub-only problem:** Downloading full raw releases (such as DESI DR1 redshifts/spectra, DES DR2 catalogs, or SDSS tables) over the public internet can take days or weeks and saturate your network bandwidth.
	- **Hub-and-spoke fix:** You push `WHERE` filters, spatial cross-matches, and column selections to the remote Spoke's database servers (TAP/ADQL or CasJobs). Only the final, filtered subset (often megabytes instead of terabytes) ever crosses the network.

2. Avoids Local Disk & Cloud Quota Exhaustion

	- **Hub-only problem:** Storing raw and intermediate FITS/CSV files from multiple surveys quickly fills up local SSDs or blows past strict cloud limits (like SciServer’s **10 GB** persistent storage quota).
	- **Hub-and-spoke fix:** Intermediate joins and staging tables live inside the Spokes' free personal storage pools (such as Astro Data Lab's **250 GB `MyDB`** and **1 TB `VOSpace`**), keeping your Hub's disk clean for code, Git history, and MCMC chains.

3. Offloads Heavy Joins From Hub RAM & CPU

	- **Hub-only problem:** Joining a 100-million-row photometric catalog with a spectroscopic catalog locally in Python (`pandas` or `astropy.table`) easily requires 64–256 GB of RAM and heavy indexing overhead.
	- **Hub-and-spoke fix:** Enterprise database engines at NOIRLab, ESA, and JHU execute pre-indexed spatial joins (using HEALPix/HTM/Q3C indices) on dedicated database clusters, freeing your Hub's RAM exclusively for statistical inference (`Cobaya`, `emcee`, `NumPyro`).

4. Gives You Fresh Data Without Manual Mirroring
	
	- **Hub-only problem:** Maintaining local copies of external surveys requires writing brittle download/sync scripts (`rsync`/`wget`) and manually tracking new data releases or schema updates.
	- **Hub-and-spoke fix:** Querying live TAP endpoints guarantees your pipeline always runs against the latest calibrated tables and pre-computed cross-matches maintained by the observatory teams.

### Quick Trade-Off Check: When Hub-Only Still Makes Sense

While hub-and-spoke is strictly better for **catalogs and targeted spectra**, a **hub-only** approach (specifically choosing a cloud Hub co-located with the data, like ESA Datalabs for Euclid images or SciServer for SDSS MaNGA datacubes) is still better if you need **pixel-level access to millions of raw images**, where network latency per file would slow down remote API calls.

## 1. Architecture of a Cosmology Hub-and-Spoke Setup

**The hub-and-spoke workflow treats one environment (either your local Ubuntu machine or a high-RAM container like SciServer/ESA Datalabs) as your central "Hub" for full pipeline orchestration, while treating remote science platforms (like Astro Data Lab or MAST) as "Spokes" that execute heavy SQL queries and cutouts close to their raw petabyte archives.**

Instead of downloading terabytes of raw FITS files or running out of RAM on a 3–9 GB notebook server, you push the heavy data reduction out to the Spokes and pull only compact, analysis-ready summary tables back to your Hub.

- **The Hub (Where your code, AI agent, and RAM live):**
    - **Best choices:** Your local **Ubuntu** machine (unlimited persistence, direct IDE/Codex CLI integration) or a **SciServer / ESA Datalabs** container (if you need 32–240 GB of cloud RAM or mounted SDSS/Euclid volumes).
    - **What runs here:** Your Git repository, your AI coding agent (Codex CLI), cross-survey joint likelihoods, MCMC samplers (`emcee`, `Cobaya`, `NumPyro`), and ML models.
- **The Spokes (Where the raw survey petabytes live):**
    - **Astro Data Lab Spoke:** Executes PostgreSQL/TAP queries on **DESI DR1** and **DES DR2** (`MyDB` 250 GB space) and fetches selected spectra via `sparclclient`.
    - **ESA Datalabs / Gaia TAP Spoke:** Filters **Euclid** or **Gaia** catalogs via ADQL before anything crosses the network.
    - **SciServer CasJobs Spoke:** Runs SQL joins on **SDSS/eBOSS** catalogs or queries simulation halos.

---

## 2. How Data Flows Step-by-Step

1. **Server-Side Filtering (Spoke):** From a single Python script in your Hub, you submit asynchronous **TAP/ADQL** queries (`pyvo` or `astroquery.utils.tap`) to the Spoke's database engine. All spatial cross-matches, quality cuts, and aggregations happen on the observatory's database servers—never in your Hub's RAM.
2. **Intermediate Staging (`MyDB` / `VOSpace`):** For multi-step joins (e.g., matching DESI redshifts with DES photometry), you save intermediate tables inside the Spoke's personal database (`MyDB` on Data Lab or CasJobs) so you don't re-query millions of rows if your Hub script restarts.
3. **Compact Payload Transfer (Spoke → Hub):** You download only the final filtered columns (e.g., `(RA, Dec, z, mag, weight)`) as compressed Parquet or FITS tables—turning a 500 GB raw survey problem into a 50 MB local dataframe.
4. **Joint Inference (Hub):** Your Hub combines the clean tables from multiple Spokes (e.g., DESI BAO + Pantheon+ Supernovae + Euclid weak lensing) in memory to run cosmological parameter inference.

---

## 3. Why This Solves some specific bottlenecks

- **Bypasses Astro Data Lab's 3–9 GB RAM Cap:** Because Data Lab's PostgreSQL engine handles the heavy table joins on the server side, you never hit Python kernel OOM crashes on Data Lab's notebook nodes.
- **Bypasses SciServer's 10 GB Storage Limit:** Keeping raw/intermediate tables in Data Lab's **250 GB `MyDB` / 1 TB `VOSpace`** keeps your SciServer persistent volume (or local disk) lean for code and MCMC chains.
- **Keeps Your AI Coding Agent Unified:** Your Codex CLI agent stays in one filesystem (your Hub), maintaining full context across your entire pipeline instead of splitting code across three disconnected browser tabs.

---

## 4. Practical Caveats to Watch For

- **Authentication tokens:** Automated scripts calling Spokes from a Hub require non-interactive authentication (such as a saved Data Lab login token or TAP credentials stored in a `.netrc` / environment file with `chmod 600`).
- **Network throttling on cutouts:** TAP catalog queries are fast over the network, but pulling tens of thousands of individual image cutouts (`SIA`) over HTTP can be slow—if your project requires heavy pixel-level image processing, run that step inside the Spoke's own compute environment (e.g., inside ESA Datalabs for Euclid images) and only send extracted features back to the Hub.
