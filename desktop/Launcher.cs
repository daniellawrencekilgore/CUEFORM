using System;
using System.Diagnostics;
using System.IO;
using System.Windows.Forms;

class Cueform {
    [STAThread]
    static int Main(string[] args) {
        bool test = args.Length == 1 && args[0] == "--cueform-smoke";
        string folder = Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "App");
        try {
            var start = new ProcessStartInfo(Path.Combine(folder, "CUEFORM.exe"), test?"--cueform-smoke":"");
            start.WorkingDirectory = folder;
            start.UseShellExecute = false;
            using (var app = Process.Start(start)) {
                if (!test) return 0;
                app.WaitForExit();
                return app.ExitCode;
            }
        } catch (Exception) {
            if (!test) MessageBox.Show("Extract the entire ZIP and keep the App folder next to CUEFORM.exe.", "CUEFORM");
            return 1;
        }
    }
}
