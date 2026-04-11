const path = require("path");
const { spawn } = require("child_process");
const express = require("express");
const bodyParser = require("body-parser");
const formidable = require("formidable");

const app = express();

// For parsing the req.body
app.use(bodyParser.urlencoded({ extended: false }));

// For Serving Files
app.use(express.static(`${__dirname}/public`));

app.get("/", (req, res) => {
  res.sendFile(`${__dirname}/public/index.html`);
});

app.post("/check", (req, res) => {
    const formData = new formidable.IncomingForm();

    formData.parse(req, (err, fields, files) => {
        if (err) return res.status(500).send("Upload Error");

        // 1. Point to your .venv Python (use the absolute path)

        //D:\document\Automated-Cheque-Verification-master\cheque-verification\main.py
        const pythonPath = "D:\\document\\Automated-Cheque-Verification-master\\cheque-verification\\.venv\\Scripts\\python.exe";
       // const pythonPath = "D:\\document\\Automated-Cheque-Verification-master\\cheque-verification\\.venv\\Scripts\\python.exe";
       
        //const pythonPath = "D:/document/Automated-Cheque-Verification-master/cheque-verification/.venv/Scripts/python.exe";
        
        // 2. Point to your main.py script
        const scriptPath = "D:\\document\\Automated-Cheque-Verification-master\\cheque-verification\\main.py";

        // 3. DEFINE 'arr' HERE (The arguments for Python)
        // We pass the script path, the uploaded file path, and the account number
        const filePath = files.myFile.filepath || files.myFile.path;
        const accountNumber = fields.account_number;
        
        const arr = [scriptPath, filePath, accountNumber];

        // 4. Now 'arr' exists, so 'spawn' will work
        const childPython = spawn(pythonPath, arr);

        // Debugging logs
        childPython.stdout.on("data", (data) => console.log(`Python: ${data}`));
        childPython.stderr.on("data", (data) => console.error(`Python Error: ${data}`));

        childPython.on("close", (code) => {
            if (code === 0) {
                res.sendFile(path.join(__dirname, "public/correct.html"));
            } else {
                res.sendFile(path.join(__dirname, "public/wrong.html"));
            }
        });
    });
});

// app.post("/check", (req, res) => {
//   const formData = new formidable.IncomingForm();

//   formData.parse(req, (err, fields, files) => {
//     if (err) return res.status(500).send("Upload Error");

//     // 1. USE THE PATH, NOT THE NAME
//     // files.myFile.path is the actual location on the server's disk
//     let pythonArgs = [
//       path.join(__dirname, "../cheque-verification/main.py"),
//       files.myFile.path, 
//       fields.account_number
//     ];

//      const childPython = spawn("python", pythonArgs);

//     // In index.js
// // const pythonPath = path.join(__dirname, "../cheque-verification/.venv/Scripts/python.exe");
// // const childPython = spawn(pythonPath, arr);

//     // 2. DEBUGGING: See Python's output in your Node console
//     childPython.stdout.on('data', (data) => {
//       console.log(`Python Output: ${data}`);
//     });

//     childPython.stderr.on('data', (data) => {
//       console.error(`Python Error: ${data}`);
//     });

//     childPython.on("close", (code) => {
//       console.log(`Python process exited with code ${code}`);
//       if (code === 0) {
//         res.sendFile(path.join(__dirname, "public/correct.html"));
//       } else {
//         res.sendFile(path.join(__dirname, "public/wrong.html"));
//       }
//     });
//   });
// });

// app.post("/check", (req, res) => {
//   // Array of arguments passed to the python file
//   let arr = [path.join(`${__dirname}/../cheque-verification/main.py`)];
//   var formData = new formidable.IncomingForm();

//   // Getting the file and fields
//   formData.parse(req, (err, fields, files) => {
//     // Adding Arguments to pass to python child process
//     arr.push(files.myFile.name, fields.account_number);
//     // console.log(arr);

//     // Running the child process
//     const childPython = spawn("python", arr);

//     // Based on the code received after execution return html files
//     childPython.on("close", (code) => {
//       // console.log(code);
//       if (code == 0) {
//         res.sendFile(`${__dirname}/public/correct.html`);
//       } else {
//         res.sendFile(`${__dirname}/public/wrong.html`);
//       }
//     });
//   });
// });

app.listen("8000", () => {
  console.log("Server running on port 8000");
});
