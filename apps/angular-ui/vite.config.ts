import { defineConfig } from "vite"
import { angular } from "@angular-devkit/build-angular/plugins/vite"

export default defineConfig({
  plugins: [angular()],
  server: {
    host: "0.0.0.0",
    port: 4200,
    strictPort: true,
    allowedHosts: ["ec2-13-201-23-171.ap-south-1.compute.amazonaws.com", "13.201.23.171", "localhost"],
    hmr: {
      host: "ec2-13-201-23-171.ap-south-1.compute.amazonaws.com",
      port: 4200,
    },
  },
})
