*This project has been created as part of the 42 curriculum by srasolov.*

# NetPractice

## Description

NetPractice is a hands-on introduction to the basics of computer networking. The goal is to fix 10 broken, simulated network diagrams by correctly configuring IP addresses, subnet masks, default gateways and routing tables so that the hosts defined in each level's goals can communicate with each other.

The networks are not real: they are displayed in a training interface that runs in a web browser. Each level shows a non-functioning network (hosts, routers, switches and the internet) with some editable fields. The logs at the bottom of the page explain why a packet fails (invalid IP, missing gateway, no matching route, etc.).

Through the 10 levels, the project covers:

- Assigning valid IP addresses inside a subnet (network address, broadcast address, usable host range).
- Choosing and reading subnet masks (dotted decimal and CIDR notation).
- Configuring default gateways and routing tables on hosts and routers.
- Connecting several subnets through one or more routers.
- Avoiding overlapping subnets and duplicate addresses.

## Instructions

### Running the training interface

1. Download the archive attached to the project page and extract it in any folder.
2. In that folder, run:

   ```bash
   ./run.sh
   ```

   This launches a local web server and opens the interface in your default browser.

3. If `run.sh` does not work, start the server manually and open the page yourself:

   ```bash
   python3 -m http.server 49242
   ```

   Then go to `http://localhost:49242` (the port number can be changed).

### Using the interface

1. In the **Training** tab, enter your intranet login (this is mandatory: it is used to generate your personal configuration).
2. Click **Start!**.
3. Edit the unshaded fields (IP addresses, masks, routes) of the diagram.
4. Click **Check again** to verify your configuration, and read the logs at the bottom of the page if the status is KO.
5. Once the level is solved, click **Get my config** to export your configuration, **then** click **Next level**.

The **Evaluation** tab generates a random configuration and is used to practice for the defense.

### Submission requirements

- 10 exported configuration files (one per level, obtained with **Get my config**) must be placed at the **root of the repository**.
- The login must have been entered in the interface before exporting, otherwise the files will be invalid.
- Only the work present in the repository is evaluated.
- During the defense, three random levels must be solved within a limited time, without external tools (a simple calculator such as `bc` is tolerated).

Expected repository layout:

```
.
├── README.md
├── <exported config, level 1>
├── <exported config, level 2>
├── ...
└── <exported config, level 10>
```

## Resources

- [TCP/IP: Transmission Control Protocol/ Internet Protocol](https://www.fortinet.com/resources/cyberglossary/tcp-ip)

- [Subnet mask](https://www.stackscale.fr/blog/masques-de-sous-reseau-guide-complet-pour-les-professionnels-de-linfrastructure/)

- [computer network](https://www.formip.com/pages/blog/reseau-informatique-comprendre-les-bases)

- [Concept on the gateway](https://www.appvizer.fr/magazine/services-informatiques/gestion-informatique/gateway-glossaire)

### Use of AI


AI tools were used as a learning aid only, not to solve the levels automatically:

- To clarify concepts (subnet masks, CIDR notation, role of the default gateway, difference between a router and a switch).
- To get feedback on my own reasoning and to check my manual calculations of network and broadcast addresses.
- To help structure and proofread this README.

All the level configurations were solved and understood by me, and every AI-generated explanation was checked against the references above and discussed with peers.
