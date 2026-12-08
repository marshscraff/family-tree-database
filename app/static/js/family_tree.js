
const personId = Number(window.location.pathname.split("/").pop());

const cardWidth = 190;
const cardHeight = 90;
const horizontalGap = 50;
const verticalGap = 180;

const svg = d3.select("#family-tree")
    .append("svg")
    .attr("width", "100%")
    .attr("height", "100%")
    .attr("viewBox", "0 0 1800 1400");

const graph = svg.append("g");

const zoom = d3.zoom()
    .scaleExtent([0.2, 3])
    .on("zoom", event => {
        graph.attr("transform", event.transform);
    });

svg.call(zoom);

document.getElementById("zoom-in").addEventListener("click", () => {
    svg.transition().call(zoom.scaleBy, 1.3);
});

document.getElementById("zoom-out").addEventListener("click", () => {
    svg.transition().call(zoom.scaleBy, 0.7);
});

document.getElementById("reset-zoom").addEventListener("click", () => {
    svg.transition().call(zoom.transform, d3.zoomIdentity);
});

const people = new Map();
const families = new Map();
const expanded = new Set();

function addPerson(person) {
    if (!person || !person.person_id) return;

    if (!people.has(person.person_id)) {
        people.set(person.person_id, {
            id: person.person_id,
            name: person.full_name || "Unknown",
            gender: person.gender || "Unknown",
            birthDate: person.birth_date || null,
            deathDate: person.death_date || null,
            x: 0,
            y: 0
        });
    }
}

function addFamilies(data) {
    for (const family of data.families || []) {
        const familyId = family.family_id;

        families.set(familyId, {
            familyId,
            personRole: family.person_role,
            members: family.members
        });

        for (const member of family.members) {
            addPerson(member);
        }
    }

    addPerson(data.person);
}

function drawCard(selection, person) {
    const card = selection.append("g")
        .attr("class", "person-card")
        .attr("transform", `translate(${person.x},${person.y})`)
        .style("cursor", "pointer")
        .on("click", () => {
            window.location.href = `/person/${person.id}`;
        });

    card.append("rect")
        .attr("x", -cardWidth / 2)
        .attr("y", -cardHeight / 2)
        .attr("width", cardWidth)
        .attr("height", cardHeight)
        .attr("rx", 8)
        .attr("fill", person.id === personId ? "#dbeafe" : "#f8fafc")
        .attr("stroke", "#64748b")
        .attr("stroke-width", 1.5);

    card.append("text")
        .attr("text-anchor", "middle")
        .attr("y", -18)
        .attr("font-weight", "bold")
        .attr("font-size", "12px")
        .text(person.name.length > 26
            ? person.name.substring(0, 23) + "..."
            : person.name);

    card.append("text")
        .attr("text-anchor", "middle")
        .attr("y", 5)
        .attr("font-size", "11px")
        .attr("fill", "#475569")
        .text(person.gender);

    card.append("text")
        .attr("text-anchor", "middle")
        .attr("y", 27)
        .attr("font-size", "10px")
        .attr("fill", "#475569")
        .text(person.birthDate || "Birth date unknown");
}

function drawLine(x1, y1, x2, y2) {
    graph.append("path")
        .attr("d", `M${x1},${y1} V${(y1 + y2) / 2} H${x2} V${y2}`)
        .attr("fill", "none")
        .attr("stroke", "#94a3b8")
        .attr("stroke-width", 2);
}

function renderTree() {
    graph.selectAll("*").remove();

    const root = people.get(personId);
    if (!root) return;

    const parentFamilies = [];
    const spouseFamilies = [];

    for (const family of families.values()) {
        if (family.personRole === "CHILD") {
            parentFamilies.push(family);
        } else {
            spouseFamilies.push(family);
        }
    }

    // Put the selected person in the center.
    root.x = 900;
    root.y = 650;

// Lay out parents above the selected person.
// Keep siblings on the selected person's generation.
for (const family of parentFamilies) {
    const parents = family.members.filter(m =>
        m.role === "HUSB" || m.role === "WIFE"
    );

    const siblings = family.members.filter(m =>
        m.role === "CHILD"
    );

    // Parents share a row above.
    const parentStartX = root.x -
        ((parents.length - 1) * (cardWidth + horizontalGap)) / 2;

    parents.forEach((member, index) => {
        const person = people.get(member.person_id);
        if (!person) return;

        person.x = parentStartX + index * (cardWidth + horizontalGap);
        person.y = 400;
    });

    // Siblings and selected person share one row.
const otherSiblings = siblings.filter(
    member => member.person_id !== personId
);

const generation = [...otherSiblings, { person_id: personId }];

const generationStartX = root.x -
    ((generation.length - 1) * (cardWidth + horizontalGap)) / 2;

generation.forEach((member, index) => {
    const person = people.get(member.person_id);
    if (!person) return;

    person.x = generationStartX +
        index * (cardWidth + horizontalGap);

    person.y = root.y;
});
}

    // Lay out each spouse family separately below.
    const branchWidth = 1800 / Math.max(spouseFamilies.length, 1);

    // Lay out spouse branches with enough room for all children.
const branchWidths = spouseFamilies.map(family => {
    const children = family.members.filter(m => m.role === "CHILD");

    return Math.max(
        350,
        children.length * (cardWidth + horizontalGap) + 100
    );
});

const totalBranchWidth = branchWidths.reduce((a, b) => a + b, 0);
let branchStartX = 900 - totalBranchWidth / 2;

spouseFamilies.forEach((family, index) => {
    const branchWidth = branchWidths[index];
    const centerX = branchStartX + branchWidth / 2;

    const spouse = family.members.find(m =>
        m.role === "HUSB" || m.role === "WIFE"
    );

    const children = family.members.filter(m => m.role === "CHILD");

    if (spouse) {
        const person = people.get(spouse.person_id);

        if (person) {
            person.x = centerX;
            person.y = 850;
        }
    }

    const childStartX = centerX -
        ((children.length - 1) * (cardWidth + horizontalGap)) / 2;

    children.forEach((child, childIndex) => {
        const person = people.get(child.person_id);
        if (!person) return;

        person.x = childStartX +
            childIndex * (cardWidth + horizontalGap);

        person.y = 1080;
    });

    branchStartX += branchWidth;
});

    // Draw parent and sibling connections.
for (const family of parentFamilies) {
    const parents = family.members.filter(m =>
        m.role === "HUSB" || m.role === "WIFE"
    );

    const children = family.members.filter(m =>
        m.role === "CHILD"
    );

    const parentPeople = parents
        .map(member => people.get(member.person_id))
        .filter(Boolean);

    const childPeople = children
    .map(member => people.get(member.person_id))
    .filter(Boolean);

childPeople.push(root);
    if (parentPeople.length === 0 || childPeople.length === 0) {
        continue;
    }

    // Find the center of the parents.
    const parentCenterX = parentPeople.reduce(
        (sum, person) => sum + person.x, 0
    ) / parentPeople.length;

    const parentBottomY = parentPeople[0].y + cardHeight / 2;
    const childTopY = root.y - cardHeight / 2;
    const middleY = (parentBottomY + childTopY) / 2;

    // Connect parents to their shared family line.
    parentPeople.forEach(person => {
        graph.append("path")
            .attr("d", `M${person.x},${parentBottomY} V${middleY} H${parentCenterX}`)
            .attr("fill", "none")
            .attr("stroke", "#94a3b8")
            .attr("stroke-width", 2);
    });

    // Horizontal line connecting all siblings.
    const childXs = childPeople.map(person => person.x);
    const leftX = Math.min(...childXs);
    const rightX = Math.max(...childXs);

    graph.append("line")
        .attr("x1", leftX)
        .attr("y1", middleY)
        .attr("x2", rightX)
        .attr("y2", middleY)
        .attr("stroke", "#94a3b8")
        .attr("stroke-width", 2);

    // Vertical connections to each child.
    childPeople.forEach(person => {
        graph.append("line")
            .attr("x1", person.x)
            .attr("y1", middleY)
            .attr("x2", person.x)
            .attr("y2", childTopY)
            .attr("stroke", "#94a3b8")
            .attr("stroke-width", 2);
    });
}

    for (const family of spouseFamilies) {
        const spouse = family.members.find(m =>
            m.role === "HUSB" || m.role === "WIFE"
        );

        if (!spouse) continue;

        const spousePerson = people.get(spouse.person_id);
        if (!spousePerson) continue;

        drawLine(root.x, root.y + 45, spousePerson.x, spousePerson.y - 45);

        const children = family.members.filter(m => m.role === "CHILD");

        for (const child of children) {
            const childPerson = people.get(child.person_id);
            if (childPerson) {
                drawLine(
                    spousePerson.x,
                    spousePerson.y + 45,
                    childPerson.x,
                    childPerson.y - 45
                );
            }
        }
    }

    // Draw all people.
    for (const person of people.values()) {
        drawCard(graph, person);
    }
}

async function expandPerson(id) {
    if (expanded.has(id)) return;

    try {
        const response = await fetch(`/api/person/${id}`);
        if (!response.ok) throw new Error("Could not load relatives.");

        const data = await response.json();

        addFamilies(data);
        expanded.add(id);

        renderTree();
    } catch (error) {
        console.error(error);
        alert("Could not load this person's relatives.");
    }
}

async function startTree() {
    try {
        const response = await fetch(`/api/person/${personId}`);
        if (!response.ok) throw new Error("Could not load starting person.");

        const data = await response.json();

        addFamilies(data);
        expanded.add(personId);

        renderTree();
    } catch (error) {
        console.error(error);
    }
}

startTree();
