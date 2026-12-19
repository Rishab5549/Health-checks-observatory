const API="http://localhost:8000";
const charts={};
let isRefreshing=false;
const el=id=>document.getElementById(id);

function setText(id,value){
    el(id).textContent=value ?? "Unavailable";
}

function number(value){
    if (value==null || value==="") return null;

    const n=Number(String(value).replace("%",""));
    return Number.isFinite(n)? n:null;
    
}

function percent(value){
    const n=number(value);
    return n===null ? "Unavailable":`${n.toFixed(1)}%`;
}

function progress(id,value){
    el(id).style.width=`${Math.max(0,Math.min(number(value) ?? 0,100))}%`;
}

function setBadge(id, status){
    const value=String(status ?? "UNKNOWN").toUpperCase();
    const node=el(id);

    node.textContent=value;
    node.className="badge "+(["HEALTHY","CONNECTED"].includes(value) ? "healthy":
        ["FAILED","CRITICAL","DISCONNECTED"].includes(value) ? "failed":
        ["WARNING","DEGRADED"].includes(value) ? "warning":"neutral");
}

async function getData(endpoint){
    const response=await fetch(API+endpoint,{cache : "no-store"});

    if(!response.ok){
        throw new Error(`HTTP ${response.status}:${endpoint}`);
    }

    return await response.json();
}

function rootDisk(report){
    return report.disk?.filesystems?.find(fs=>fs.mount==="/");
}

function memoryUsage(metrics){
    if (!metrics) return null;

    const used=number(metrics["Used memory"]);
    const total=number(metrics["Total memory"]);

    if (used===null || total ===null || total<=0){
        return null;
    }
    return (used/total)*100;
}

function updateOverview(report){
    setText("hostname",report.hostname);

    setText("timestamp",`Last report : ${report.timestamp ?? "Unavailable"}`);

    setBadge("system-health",report.System_Health);

    const cpu=report.cpu ?? {};
    const memory=report.memory ?? {};
    const disk=report.disk ?? {};

    const cpuValue=cpu.status==="HEALTHY" ? cpu.metrics?.cpu_usage_percent:null;
    const memoryValue=memory.status==="HEALTHY" ? memoryUsage(memory.metrics): null;
    const diskValue=disk.status==="HEALTHY" ? rootDisk(report)?.usage_percent:null;

    setText("cpu-usage",percent(cpuValue));
    setText("memory-usage",percent(memoryValue));
    setText("disk-usage",percent(diskValue));

    progress("cpu-bar",cpuValue);
    progress("memory-bar",memoryValue);
    progress("disk-bar",diskValue);

    setText("cpu-details",cpu.status==="FAILED" ? "Collectors failed": 
        cpu.metrics?.cpu_cores !=null
        ? `${cpu.metrics.cpu_cores} CPU cores`: "Unavailable"
    );

    setText("memory-details", memory.status==="FAILED" ? "Collector failed":
        memoryValue!==null ? "Memory utilization" :"Unavailable"
    );

    setText("disk-details",disk.status==="FAILED" ? "Collector failed":
        diskValue !=null ? "Mount: /" : "Unavailable"
    );

    const alerts=Array.isArray(report.alerts) ? report.alerts:[];

    setText("active-alerts",alerts.length);
    setText("alert-details",`${alerts.length}report alert(s)`);
    
}

function addRow(table,values){
    const row=table.insertRow();

    values.forEach(value=>{row.insertCell().textContent=value ?? "--";});
    return row;
}

function emptyTable(id,columns,message){
    const table=el(id);
    table.replaceChildren();

    const cell=table.insertRow().insertCell();
    cell.colSpan=columns;
    cell.textContent=message;
}

function updateProcesses(report){
    const table=el("process-table");
    table.replaceChildren();

    const processes=Array.isArray(report.cpu?.top_processes)
    ?report.cpu.top_processes :[];
    const memoryprocesses=Array.isArray(report.memory?.top_processes)
            ?report.memory.top_processes :[];
    if (!processes.length){
        emptyTable("process-table",4,"Process data unavailable");
        return;
    }
    processes.slice(0,5).forEach(process =>{const match=memoryprocesses.find(p =>p.pid===process.pid);
        addRow(table,[process.pid,
            process.process_name,percent(process.cpu_percent),percent(match?.memory_percent ?? match?.mem_percent)
        ]);

    });
}

function updateNetwork(report){
    const table=el("network-table");
    table.replaceChildren();

    const interfaces=report.network?.interfaces ?? [];

    if (!interfaces.length){
        emptyTable("network-table",6,"network data unavailable");
        return;
    }
    interfaces.forEach(net =>{const errors=number(net.rx_errors)!== null && number(net.tx_errors)!==null?
        number(net.rx_errors)+number(net.tx_errors):"--";
        addRow(table,[net.interface_name,net.ip,net.state,net.rx_bytes,net.tx_bytes,errors]);
        });
}

function updateCollectors(report,messages){
    const container=el("collector-container");
    container.replaceChildren();

    ["cpu","memory","disk","network"].forEach(name=>{
        const row=document.createElement("div");
        row.className="collector-row";

        const label=document.createElement("span");
        label.textContent=`${name.toUpperCase()} Collector`;

        const status=document.createElement("span");
        const value=report[name]?.status ?? "UNKNOWN";

        status.textContent=value;
        status.className="badge "+(value==="HEALTHY" ? "healthy":
            value==="FAILED" ? "failed":"neutral"
        );

        row.append(label,status);
        container.appendChild(row);
    });

    const alertsContainer=el("alerts-container");
    alertsContainer.replaceChildren();

    const alerts=[...(Array.isArray(report.alerts)? report.alerts : []),
        ...messages.map(m=>`${m.collector}:${m.message} (${m.severity})`)];
    
    if(!alerts.length){
        setText("alerts-container","No alerts or collector failures");
        return;
    }
    alerts.forEach(alert=>{const box=document.createElement("div");
    box.className="alert-message";
    box.textContent=typeof alert==="string" ? alert:JSON.stringify(alert);

    alertsContainer.appendChild(box);
    });
}


function drawChart(id,statusId,history,extractor,color){
    const values=history.map(item=>extractor(item.report ?? {}));

    const valid=values.filter(value=>value!==null).length;

    setText(statusId,`${valid} measurement(s) available`);

    if (charts[id]) charts[id].destroy();

    if(typeof Chart==="undefined"){
        setText(statusId,"Chart.js unavailable");
        return;
    }
    charts[id]=new Chart(el(id),{
        type:"line",
        data:{labels:history.map(item=> item.report?.timestamp ?? "Unknown"),
        datasets:[{label:"Usage %",data:values,
            borderColor:color,backgroundColor: color,
            tension: 0.2, spanGaps: false}]},

        options:{
            responsive:true,
            maintainAspectRatio:false,
            scales:{
                y:{
                    min:0,
                    max:100
                }},
            plugins:{
                legend:{display:false}
            }}
        });
}

function updateCharts(history){
    drawChart("cpu-chart","cpu-chart-status",history,
        r=>r.cpu?.status==="HEALTHY" ? number(r.cpu.metrics?.cpu_usage_percent):
        null,"#478df5"
    );

    drawChart("memory-chart","memory-chart-status",history,
        r=>r.memory?.status==="HEALTHY" ? memoryUsage(r.memory.metrics):
        null,"#10a66c"
    );

    drawChart("disk-chart","disk-chart-status",history,
        r=>r.disk?.status==="HEALTHY" ? number(rootDisk(r)?.usage_percent)
        :null,"#e6a23c"
    );
}


function updateHistory(history){
    const table=el("history-table");
    table.replaceChildren();

    if (!history.length){
        emptyTable("history-table",5,"No previous reports");
        setText("report-details","No report selected");
        return;
    }

    [...history].reverse().forEach(item=>{

        const report=item.report ?? {};

        const row=addRow(table,[
            item.id,report.hostname,report.timestamp,report.System_Health
        ]);

        const button=document.createElement("button");
        button.type="button";
        button.textContent="Inspect";

        button.addEventListener("click",()=>{
            setText("report-details",JSON.stringify(report,null,2));
        });

    row.insertCell().appendChild(button);
    });
}

async function refreshDashboard(){
    if(isRefreshing) return;
    isRefreshing=true;

    setBadge("connection-status","CONNECTING");
    try{
        const report =await getData("/latest-report");

        updateOverview(report);
        updateProcesses(report);
        updateNetwork(report);

        const messages=report["Collector Messages"] ?? [];

        updateCollectors(report,messages);
        setBadge("connection-status","CONNECTED");
    }catch (error){
        console.error("latest-report :",error);
        setBadge("connection-status","DISCONNECTED");

        setText("hostname","Backend unavailable");
        setText("timestamp","Unable to retrieve report");
        setBadge("system-health","UNKNOWN");

        ["cpu","memory","disk"].forEach(name=>{
            setText(`${name}-usage`,"Unavailable");
            setText(`${name}-details`,"Unavailable");
            progress(`${name}-bar`,null);
        });

        setText("active-alerts","Unavailable");
        setText("alert-details","Unavailable");
        setText("collector-container","Collection status unavailable");
        setText("alerts-container","Alerts unavailable");

        emptyTable("process-table",4,"Process data unavailable");
        emptyTable("network-table",6,"Network data unavailable");
    }
    try{
        const history= await getData("/history");
        if (!Array.isArray(history)){
            throw new Error ("Invlid History response");
        }
        const limit =Number(el("history-limit").value) || 60;

        const selected=history.slice(-limit);

        updateCharts(selected);
        updateHistory(selected);
    }catch(error){
        console.error("history:",error);
        updateCharts([]);
        updateHistory([]);

        setText("report-details","Historical data unavailable");
    }
    isRefreshing=false;
}

el("refresh-button").addEventListener("click",refreshDashboard);
el("history-limit").addEventListener("change",refreshDashboard);

refreshDashboard();
setInterval(refreshDashboard,30000);