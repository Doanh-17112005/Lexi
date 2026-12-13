import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:lexilingo_app/core/theme/universe_theme.dart';

/// Supported emotional expressions for Lexi the Otter once approved
/// raster assets (`assets/mascot/lexi_otter_<variant>.png`) are provided.
enum OtterExpression {
  happy,
  thinking,
  celebrating,
  listening,
  encouraging,
  sleepy,
  confused,
}

/// Seasonal costume variants for Lexi the Otter.
enum OtterCostume {
  standard,
  santa,
}

/// Reusable mascot slot wired for `assets/mascot/lexi_otter_<variant>.png`.
///
/// Checks the bundle's [AssetManifest] before constructing [Image.asset] along
/// the approved fallback chain:
/// `variant path -> assets/mascot/lexi_otter_approved.png -> _LexiBookEmblemPlaceholder`.
///
/// Until the approved otter artwork is saved in `assets/mascot/`, this widget
/// renders an understated crisp blue Lexi book emblem placeholder — with zero
/// failed asset requests or HTTP 404s on Web, and never an unapproved otter
/// drawing or legacy parrot artwork.
class OtterMascotWidget extends StatefulWidget {
  const OtterMascotWidget({
    super.key,
    this.expression = OtterExpression.happy,
    this.costume = OtterCostume.standard,
    this.santaCostume = false,
    this.size = 72,
    this.assetPathOverride,
    this.semanticLabel,
    this.bundle,
  });

  /// Canonical approved master asset path once supplied by the user.
  static const String approvedMasterAssetPath =
      'assets/mascot/lexi_otter_approved.png';

  final OtterExpression expression;
  final OtterCostume costume;

  /// Convenience seasonal flag; when true (or when [costume] is
  /// [OtterCostume.santa]), resolves the `santa_<expression>` variant.
  final bool santaCostume;
  final double size;
  final String? assetPathOverride;
  final String? semanticLabel;

  /// Optional [AssetBundle] override for deterministic testing.
  final AssetBundle? bundle;

  bool get effectiveSantaCostume =>
      santaCostume || costume == OtterCostume.santa;

  static String assetPathFor({
    required OtterExpression expression,
    bool santaCostume = false,
  }) {
    final variant =
        santaCostume ? 'santa_${expression.name}' : expression.name;
    return 'assets/mascot/lexi_otter_$variant.png';
  }

  String get resolvedAssetPath =>
      assetPathOverride ??
      assetPathFor(
        expression: expression,
        santaCostume: effectiveSantaCostume,
      );

  /// Ordered asset resolution chain:
  /// 1) specific variant (or [assetPathOverride])
  /// 2) canonical [approvedMasterAssetPath]
  List<String> get fallbackAssetPaths {
    final primary = resolvedAssetPath;
    if (primary == approvedMasterAssetPath) {
      return <String>[primary];
    }
    return <String>[primary, approvedMasterAssetPath];
  }

  @override
  State<OtterMascotWidget> createState() => _OtterMascotWidgetState();
}

class _OtterMascotWidgetState extends State<OtterMascotWidget> {
  static final Expando<Future<AssetManifest?>> _manifestCache =
      Expando<Future<AssetManifest?>>('otter_mascot_manifest_cache');

  String? _availableAssetPath;
  AssetBundle? _activeBundle;
  final Set<String> _failedAssetPaths = <String>{};
  int _probeGeneration = 0;

  static Future<AssetManifest?> _loadCachedManifest(AssetBundle bundle) {
    final existing = _manifestCache[bundle];
    if (existing != null) return existing;

    final future = AssetManifest.loadFromAssetBundle(bundle).then<AssetManifest?>(
      (manifest) => manifest,
      onError: (_, __) => null,
    );
    _manifestCache[bundle] = future;
    return future;
  }

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    final bundle = widget.bundle ?? DefaultAssetBundle.of(context);
    if (!identical(_activeBundle, bundle)) {
      _activeBundle = bundle;
      _failedAssetPaths.clear();
      _probeManifest(bundle);
    }
  }

  @override
  void didUpdateWidget(covariant OtterMascotWidget oldWidget) {
    super.didUpdateWidget(oldWidget);
    final bundle = widget.bundle ?? DefaultAssetBundle.of(context);
    final pathChanged =
        oldWidget.resolvedAssetPath != widget.resolvedAssetPath ||
        !identical(_activeBundle, bundle);
    if (pathChanged) {
      _activeBundle = bundle;
      _failedAssetPaths.clear();
      _availableAssetPath = null;
      _probeManifest(bundle);
    }
  }

  Future<void> _probeManifest(AssetBundle bundle) async {
    final generation = ++_probeGeneration;
    final manifest = await _loadCachedManifest(bundle);

    if (!mounted || generation != _probeGeneration) return;

    String? resolved;
    if (manifest != null) {
      for (final candidate in widget.fallbackAssetPaths) {
        if (_failedAssetPaths.contains(candidate)) continue;
        final variants = manifest.getAssetVariants(candidate);
        if (variants != null && variants.isNotEmpty) {
          resolved = candidate;
          break;
        }
      }
    }

    if (_availableAssetPath != resolved) {
      setState(() {
        _availableAssetPath = resolved;
      });
    }
  }

  void _handleImageLoadError(String failedPath, AssetBundle bundle) {
    if (_failedAssetPaths.contains(failedPath)) return;
    _failedAssetPaths.add(failedPath);
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (!mounted) return;
      if (_availableAssetPath == failedPath) {
        setState(() {
          _availableAssetPath = null;
        });
      }
      _probeManifest(bundle);
    });
  }

  @override
  Widget build(BuildContext context) {
    final label =
        widget.semanticLabel ?? 'Lexi mascot (${widget.expression.name})';
    final reducedMotion =
        MediaQuery.maybeDisableAnimationsOf(context) ?? false;
    final bundle =
        widget.bundle ?? _activeBundle ?? DefaultAssetBundle.of(context);
    final assetPath = _availableAssetPath;

    final Widget content;
    if (assetPath == null) {
      content = _LexiBookEmblemPlaceholder(
        key: const ValueKey<String>('otter-placeholder'),
        size: widget.size,
      );
    } else {
      content = Image.asset(
        assetPath,
        key: ValueKey<String>(assetPath),
        bundle: bundle,
        width: widget.size,
        height: widget.size,
        fit: BoxFit.contain,
        gaplessPlayback: true,
        frameBuilder: (context, child, frame, wasSynchronouslyLoaded) {
          if (wasSynchronouslyLoaded || frame != null) {
            return child;
          }
          return _LexiBookEmblemPlaceholder(size: widget.size);
        },
        errorBuilder: (context, error, stackTrace) {
          _handleImageLoadError(assetPath, bundle);
          return _LexiBookEmblemPlaceholder(size: widget.size);
        },
      );
    }

    return Semantics(
      label: label,
      image: true,
      child: SizedBox(
        width: widget.size,
        height: widget.size,
        child: reducedMotion
            ? content
            : AnimatedSwitcher(
                duration: const Duration(milliseconds: 180),
                switchInCurve: Curves.easeOut,
                switchOutCurve: Curves.easeIn,
                child: content,
              ),
      ),
    );
  }
}

/// Understated crisp blue Lexi book emblem placeholder displayed whenever an
/// approved otter PNG is not yet present on disk / in the asset bundle.
class _LexiBookEmblemPlaceholder extends StatelessWidget {
  const _LexiBookEmblemPlaceholder({super.key, required this.size});

  final double size;

  static const Color _lexiBlue = Color(0xFF137FEC);
  static const Color _lexiBlueDark = Color(0xFF0D5FC4);

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;
    final u = context.universe;
    final fillColor = isDark
        ? const Color(0xFF102A49)
        : const Color(0xFFEAF4FF);
    final borderColor = isDark
        ? const Color(0xFF3B96FF).withValues(alpha: 0.45)
        : _lexiBlue.withValues(alpha: 0.28);
    final iconColor = isDark ? const Color(0xFF6BB5FF) : _lexiBlueDark;
    final radius = (size * 0.28).clamp(10.0, 24.0);

    return Container(
      key: const Key('lexi-book-emblem-placeholder'),
      width: size,
      height: size,
      decoration: BoxDecoration(
        color: fillColor,
        borderRadius: BorderRadius.circular(radius),
        border: Border.all(color: borderColor, width: 1.5),
        boxShadow: [
          BoxShadow(
            color: u.shadowColor,
            blurRadius: 10,
            offset: const Offset(0, 3),
          ),
        ],
      ),
      child: Center(
        child: Icon(
          Icons.menu_book_rounded,
          size: (size * 0.48).clamp(18.0, 56.0),
          color: iconColor,
        ),
      ),
    );
  }
}
