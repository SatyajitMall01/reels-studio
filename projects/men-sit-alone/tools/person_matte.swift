// Reel-local (men-sit-alone): person matte from macOS Vision (VNGeneratePersonSegmentationRequest, accurate),
// free and on-device, instead of a paid background remover. Reads PNG frames from a folder, writes one 8-bit
// mask PNG per frame (white = person) at the frame's size into the output folder.
//
// Usage: swift projects/men-sit-alone/tools/person_matte.swift <frames_dir> <out_dir>
import Foundation
import Vision
import CoreImage
import ImageIO
import UniformTypeIdentifiers

let args = CommandLine.arguments
guard args.count == 3 else { print("usage: person_matte.swift <frames_dir> <out_dir>"); exit(1) }
let inDir = URL(fileURLWithPath: args[1]), outDir = URL(fileURLWithPath: args[2])
try? FileManager.default.createDirectory(at: outDir, withIntermediateDirectories: true)
let files = try FileManager.default.contentsOfDirectory(atPath: inDir.path).filter { $0.hasSuffix(".png") }.sorted()
let ctx = CIContext()
let req = VNGeneratePersonSegmentationRequest()
req.qualityLevel = .accurate
req.outputPixelFormat = kCVPixelFormatType_OneComponent8
for f in files {
    let url = inDir.appendingPathComponent(f)
    guard let src = CGImageSourceCreateWithURL(url as CFURL, nil), let img = CGImageSourceCreateImageAtIndex(src, 0, nil) else { continue }
    let h = VNImageRequestHandler(cgImage: img, options: [:])
    try h.perform([req])
    guard let buf = req.results?.first?.pixelBuffer else { print("no mask \(f)"); continue }
    var m = CIImage(cvPixelBuffer: buf)
    let sx = CGFloat(img.width) / m.extent.width, sy = CGFloat(img.height) / m.extent.height
    m = m.transformed(by: CGAffineTransform(scaleX: sx, y: sy))
    guard let cg = ctx.createCGImage(m, from: CGRect(x: 0, y: 0, width: img.width, height: img.height),
                                     format: .L8, colorSpace: CGColorSpaceCreateDeviceGray()) else { continue }
    let out = outDir.appendingPathComponent(f)
    let dst = CGImageDestinationCreateWithURL(out as CFURL, UTType.png.identifier as CFString, 1, nil)!
    CGImageDestinationAddImage(dst, cg, nil); CGImageDestinationFinalize(dst)
}
print("✓ \(files.count) masks → \(outDir.path)")
