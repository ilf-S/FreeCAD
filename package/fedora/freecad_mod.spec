# Some configuration options for other environments
# rpmbuild --without=bundled_zipios: don't use bundled version of zipios++
%bcond_without  bundled_zipios
# rpmbuild --with=bundled_pycxx:  use bundled version of pycxx
# Default: external (Fedora's python3-pycxx), driven by FREECAD_USE_EXTERNAL_PYCXX.
# The earlier F43 failure was NOT external itself but a MIX (system .cxx source
# compiled against bundled headers) from the obsolete PYCXX_INCLUDE_DIR/
# PYCXX_SOURCE_DIR flags. With FREECAD_USE_EXTERNAL_PYCXX=TRUE, source and
# headers both come from python3-pycxx-devel and are self-consistent.
# Fallback: if Fedora's python3-pycxx lags a future Python bump, build
# --with bundled_pycxx to use FreeCAD's in-tree copy instead.
%bcond_with bundled_pycxx
# rpmbuild --without=bundled_smesh:  don't use bundled version of Salome's Mesh
%bcond_without bundled_smesh
# rpmbuild --without=bundled_gtest:  don't use bundled version of gtest and gmock
%bcond_with bundled_gtest

# rpmbuild --without=tests   exclude tests in %%check
%bcond_without tests
# rpmbuild --without=debug_info don't generate package with debug info
%bcond_without debug_info

# Fallbacks if not passed from rpmbuild (local builds, etc.)
%{!?gcount:%global gcount 0}

%global prerel dev_%{gcount}

Name:           freecad
Epoch:          1
Version:        27.1.0~%{prerel}
Release:        1%{?dist}

Summary:        A general purpose 3D CAD modeler
Group:          Applications/Engineering
License:        LGPL-2.0-or-later
URL:            https://www.freecad.org/

Source0:        freecad-sources.tar.gz


# Maintainers:  keep this list of plugins up to date
# List plugins in %%{_libdir}/%%{name}/lib, less '.so' and 'Gui.so', here
%global plugins AssemblyApp AssemblyGui CAMSimulator DraftUtils Fem FreeCAD Import Inspection MatGui Materials Measure Mesh MeshPart Part PartDesignGui Path PathApp PathSimulator Points QtUnitGui ReverseEngineering Robot Sketcher Spreadsheet Start Surface TechDraw Web _PartDesign area flatmesh libDriver libDriverDAT libDriverSTL libDriverUNV libE57Format libMEFISTO2 libSMDS libSMESH libSMESHDS libStdMeshers libarea-native tsp_solver libNETGENPlugin libClipper2Z surface_generator

%global exported_libs libOndselSolver


# See FreeCAD-main/src/3rdParty/salomesmesh/CMakeLists.txt to find this out.
%global bundled_smesh_version 7.7.1.0
# See /src/3rdParty/PyCXX/CXX/Version.h to find this out.
%global bundled_pycxx_version 7.1.9
# See /src/3rdParty/OndselSolver/CMakeLists.txt to find this out.
%global bundled_ondsel_solver_version 1.0.1

# Utilities
BuildRequires:  cmake gcc-c++ gettext doxygen swig graphviz gcc-gfortran desktop-file-utils tbb-devel ninja-build strace
%if %{with tests}
BuildRequires:  xorg-x11-server-Xvfb python3-typing-extensions
%if %{without bundled_gtest}
BuildRequires: gtest-devel gmock-devel
%endif
%endif

# Development Libraries
# ADDED (nightly): gmsh-devel and netgen for FEM meshers
BuildRequires:  gmsh-devel
# FreeCAD's bundled SMESH is incompatible with Netgen >= 6.2.2605
BuildRequires:  netgen-mesher-devel = 6.2.2604
BuildRequires:  netgen-mesher-devel-private = 6.2.2604
BuildRequires:  python3-netgen-mesher = 6.2.2604
BuildRequires:  boost-devel Coin4-devel eigen3-devel freeimage-devel fmt-devel libglvnd-devel libicu-devel libspnav-devel libXmu-devel med-devel mesa-libEGL-devel mesa-libGLU-devel opencascade-devel openmpi-devel python3 python3-devel python3-lark python3-matplotlib python3-pivy python3-pybind11 python3-pyside6-devel python3-shiboken6-devel pyside6-tools qt6-qttools-static qt6-qtsvg-devel vtk-devel xerces-c-devel yaml-cpp-devel
#pcl-devel
%if %{without bundled_smesh}
BuildRequires:  smesh-devel
%endif
%if %{without bundled_zipios}
BuildRequires:  zipios++-devel
%endif
%if %{without bundled_pycxx}
BuildRequires:  python3-pycxx-devel
%endif
# For appdata
%if 0%{?fedora}
BuildRequires:  libappstream-glib
%endif

# Packages separated because they are noarch, but not optional so require them here.
Requires:       %{name}-data = %{epoch}:%{version}-%{release}
# Obsolete old doc package since it's required for functionality.
Obsoletes:      %{name}-doc < 0.22-1

# SYNCED with upstream: added python3-ply
Requires:       hicolor-icon-theme fmt python3-matplotlib python3-pivy python3-collada python3-pyside6 qt6-assistant python3-typing-extensions python3-defusedxml python3-ply
# ADDED (nightly): Meshing runtime requirements
Requires:       gmsh
Requires:        netgen-mesher = 6.2.2604

%if %{with bundled_smesh}
Provides:       bundled(smesh) = %{bundled_smesh_version}
%endif
%if %{with bundled_pycxx}
Provides:       bundled(python-pycxx) = %{bundled_pycxx_version}
%endif
Provides:       bundled(libondselsolver) = %{bundled_ondsel_solver_version}

Recommends:     python3-pysolar IfcOpenShell-python3



# plugins and private shared libs in %%{_libdir}/freecad/lib are private;
# prevent private capabilities being advertised in Provides/Requires
%global plugin_exclude %( for i in %{plugins}; do  echo -n "\|$i\(Gui\)\?"; done )
# prevent declaring Requires for internal FreeCAD libraries
%global lib_exclude %( for i in %{exported_libs}; do echo -n "\|$i"; done )
%global __requires_exclude_from ^%{_libdir}/%{name}/(lib|Mod)/.*
%global __provides_exclude_from ^%{_libdir}/%{name}/Mod/.*
%global __provides_exclude ^(libFreeCAD.*%{plugin_exclude})\.so.*
%global __requires_exclude ^(libFreeCAD.*%{plugin_exclude}%{lib_exclude})\.so.*



%description
FreeCAD is a general purpose Open Source 3D CAD/MCAD/CAx/CAE/PLM modeler, aimed
directly at mechanical engineering and product design but also fits a wider
range of uses in engineering, such as architecture or other engineering
specialities.

It is a feature-based parametric modeler with a modular software
architecture which makes it easy to provide additional functionality without
modifying the core system.

%package data
Summary:        Data files for FreeCAD
BuildArch:      noarch
Requires:       %{name} = %{epoch}:%{version}-%{release}

%description data
Data files for FreeCAD

%package libondselsolver-devel
Summary:        Development file for OndselSolver
BuildArch:      noarch
Requires:       %{name} = %{epoch}:%{version}-%{release}

%description libondselsolver-devel
Development file for OndselSolver


#path that contain main FreeCAD sources for cmake
%global tests_resultdir %{_datadir}/%{name}/tests_result/%{_arch}

%if %{without debug_info}
%global debug_package %{nil}
%global _enable_debug_packages 0
%endif

%prep
# NOTE (nightly): macro names in %%prep comments MUST be written with a
# doubled percent (%%setup), otherwise rpm expands them even inside a
# comment and the stray expansion runs.
# Keep the %%setup below as-is: the nightly tarball extracts to a top-level
# FreeCAD/ directory, so -n FreeCAD is required. Upstream's
# "%%setup -T -a 0 -q -c -n FreeCAD-1.0.2" would NOT match this layout.
#    %%setup -T -a 0 -q -c -n FreeCAD-1.0.2
    %setup -q -n FreeCAD

# STOPGAP (FreeCAD#27444): Fedora's netgen-mesher 6.2.2601 reports its version
# as 6.2.2402, so FindNETGEN computes NETGEN_VERSION=396130 (< 6.2.2601) and the
# NETGENPlugin compiles the obsolete `netgen::multithread` path. That symbol was
# relocated to `ngcore::multithread` in 6.2.2601, so the link fails with
# "undefined reference to netgen::multithread". Force the >=6.2.2601 code path,
# matching the actually-installed library. (6<<16)+(2<<8)+2601 = 396329.
# REMOVE once netgen-mesher reports its real version.
  #  sed -i '/LIST(APPEND NETGEN_DEFINITIONS -DNETGEN_VERSION=/i MATH(EXPR NETGEN_VERSION_C "(6 << 16) + (2 << 8) + 2601")' cMake/FindNETGEN.cmake
%build
     # Deal with cmake projects that tend to link excessively.
    LDFLAGS='-Wl,--as-needed -Wl,--no-undefined'; export LDFLAGS

    %cmake \
        -DCMAKE_INSTALL_PREFIX=%{_libdir}/%{name} \
        -DCMAKE_INSTALL_DOCDIR=%{_docdir}/%{name} \
        -DCMAKE_INSTALL_INCLUDEDIR=%{_includedir} \
        -DRESOURCEDIR=%{_datadir}/%{name} \
        -DFREECAD_USE_EXTERNAL_COIN_PIVY=TRUE \
        -DFREECAD_USE_EXTERNAL_FMT=TRUE \
        -DFREECAD_USE_PCL:BOOL=OFF \
        -DFREECAD_QT_VERSION:STRING=6 \
        -DBUILD_DYNAMIC_LINK_PYTHON=ON \
        -DOpenGL_GL_PREFERENCE=GLVND \
        -DUSE_OCC=TRUE \
        -DBUILD_FEM_NETGEN=ON \
        -DBUILD_FEM_GMSH=ON \
    %if %{without bundled_pycxx}
        -DFREECAD_USE_EXTERNAL_PYCXX=TRUE \
    %endif
    %if %{without bundled_smesh}
        -DFREECAD_USE_EXTERNAL_SMESH=TRUE \
    %endif
    %if %{without bundled_zipios}
        -DFREECAD_USE_EXTERNAL_ZIPIOS=TRUE \
    %endif
    %if %{with tests}
        -DENABLE_DEVELOPER_TESTS=TRUE \
    %if %{without bundled_gtest}
        -DFREECAD_USE_EXTERNAL_GTEST=TRUE \
    %else
        -DINSTALL_GTEST=OFF \
        -DINSTALL_GMOCK=OFF \
    %endif
    %else
        -DENABLE_DEVELOPER_TESTS=FALSE \
    %endif
        -DONDSELSOLVER_BUILD_EXE=TRUE \
        -DBUILD_GUI=TRUE \
        -G Ninja

    %cmake_build


%install
    %cmake_install

    # Symlink binaries to /usr/bin
    mkdir -p %{buildroot}%{_bindir}
    ln -s ../%{_lib}/%{name}/bin/FreeCAD %{buildroot}%{_bindir}/FreeCAD
    ln -s ../%{_lib}/%{name}/bin/FreeCADCmd %{buildroot}%{_bindir}/FreeCADCmd

    # Remove header from external library that's erroneously installed
    rm -rf %{buildroot}%{_libdir}/%{name}/include/E57Format
    rm -rf %{buildroot}%{_includedir}/gmock
    rm -rf %{buildroot}%{_includedir}/gtest

    # Bundled Clipper2 (libClipper2Z) installs its dev headers here; they are
    # build-time only for the in-tree copy and must not ship.
    rm -rf %{buildroot}%{_includedir}/clipper2

    rm -rf %{buildroot}%{_libdir}/%{name}/%{_lib}/cmake
    rm -rf %{buildroot}%{_libdir}/%{name}/%{_lib}/pkgconfig

    #Move files using `-DCMAKE_INSTALL_DATAROOTDIR=%%{_datadir}` break ctest
    mkdir -p %{buildroot}%{_datadir}
    mv %{buildroot}%{_libdir}/freecad/share/applications %{buildroot}%{_datadir}/
    mkdir -p %{buildroot}%{_metainfodir}
    mv %{buildroot}%{_libdir}/freecad/share/metainfo/* %{buildroot}%{_metainfodir}/
    mkdir -p %{buildroot}%{_datadir}
    mv %{buildroot}%{_libdir}/freecad/share/icons %{buildroot}%{_datadir}/
    mv %{buildroot}%{_libdir}/freecad/share/pixmaps %{buildroot}%{_datadir}/
    mv %{buildroot}%{_libdir}/freecad/share/mime %{buildroot}%{_datadir}/
    mv %{buildroot}%{_libdir}/freecad/share/thumbnailers %{buildroot}%{_datadir}/
    mv %{buildroot}%{_libdir}/freecad/share/pkgconfig %{buildroot}%{_datadir}/

%check


%if %{with tests}
    mkdir -p %{buildroot}%tests_resultdir
    # Provide a virtual X display for any GUI tests. %%ctest cannot be wrapped
    # directly by `xvfb-run %%ctest` — the macro expands onto its own line, so
    # xvfb-run runs with no command and ctest then runs with no display. Start
    # Xvfb manually and point DISPLAY at it instead.
    # To quarantine a known-bad test, add to ctest: -E '^Name_run$'
    Xvfb :99 -screen 0 1024x768x24 &> /dev/null &
    _xvfb_pid=$!
    export DISPLAY=:99
    sleep 3
    if %ctest &> %{buildroot}%tests_resultdir/ctest.result ;
    then
        echo "ctest OK"
    else
        echo "**** Failed ctest ****"
        touch %{buildroot}%tests_resultdir/ctest.failed
    fi
    kill $_xvfb_pid &> /dev/null || :
%endif

    desktop-file-validate %{buildroot}%{_datadir}/applications/org.freecad.FreeCAD.desktop
    %{?fedora:appstream-util validate-relax --nonet %{buildroot}%{_metainfodir}/*.metainfo.xml}

    # Bug maintainers to keep %%{plugins} macro up to date.
    %define plugin_regexp /^\\\(libFreeCAD.*%(for i in %{plugins};       do echo -n "\\\|$i"; done)\\\)\\\(\\\|Gui\\\)\\.so/d
    %define exported_libs_regexp      /^\\\(%(for i in %{exported_libs}; do echo -n "\\\|$i"; done)\\\)\\.so/d

    new_plugins=`ls %{buildroot}%{_libdir}/%{name}/%{_lib} | sed -e  '%{plugin_regexp}' -e '%exported_libs_regexp'`
    if [ -n "$new_plugins" ];
    then
        echo -e "\n\n\n**** ERROR:\n" \
            "\nPlugins not caught by regexps:" \
            "\n" $new_plugins \
            "\n\nPlugins in %{_libdir}/%{name}/lib do not exist in" \
            "\nspecfile %%{plugins} or %%{exported_libs_regexp} macro." \
            "\nPlease add these to %%{plugins} or %%{exported_libs}" \
            "\nmacro at top of specfile" \
            "\nand rebuild.\n****\n" 1>&2
        exit 1
    fi
    # Make sure there are no entries in the plugins macro that don't match plugins
    for p in %{plugins};
    do
        if [ -z "`ls %{buildroot}%{_libdir}/%{name}/%{_lib}/$p*.so`" ];
        then
            set +x
            echo -e "\n\n\n**** ERROR:\n" \
                "\nExtra entry in %%{plugins} macro with no matching plugin:" \
                "'$p'.\n\nPlease remove from %%{plugins} macro at top of" \
                "\nspecfile and rebuild.\n****\n" 1>&2
             exit 1
        fi
    done
    # Make sure there are no entries in the exported_libs_regexp macro that don't match plugins
    for d in %{exported_libs};
    do
        if [ -z "`ls %{buildroot}%{_libdir}/%{name}/%{_lib}/$d*.so`" ];
        then
            set +x
            echo -e "\n\n\n**** ERROR:\n" \
                "\nExtra entry in %%{exported_libs} macro with no matching lib:" \
                "'$d'.\n\nPlease remove from %%{exported_libs} macro at top of" \
                "\nspecfile and rebuild.\n****\n" 1>&2
             exit 1
        fi
    done

%post
    /bin/touch --no-create %{_datadir}/icons/hicolor &>/dev/null || :
    /usr/bin/update-desktop-database &> /dev/null || :
    /usr/bin/update-mime-database %{_datadir}/mime &> /dev/null || :


%postun
    if [ $1 -eq 0 ] ;
    then
        /bin/touch --no-create %{_datadir}/icons/hicolor &>/dev/null
        /usr/bin/gtk-update-icon-cache %{_datadir}/icons/hicolor &>/dev/null || :
    fi
    /usr/bin/update-desktop-database &> /dev/null || :
    /usr/bin/update-mime-database %{_datadir}/mime &> /dev/null || :


%posttrans
    /usr/bin/gtk-update-icon-cache %{_datadir}/icons/hicolor/scalable/apps &>/dev/null || :


%files
    %{_bindir}/*
    %{_metainfodir}/*
    %dir %{_libdir}/%{name}
    %{_libdir}/%{name}/bin/
    %{_libdir}/%{name}/%{_lib}/
    %{_libdir}/%{name}/Ext/
    %{_libdir}/%{name}/Mod/
    %{_libdir}/%{name}/share/
    %{_datadir}/applications/*
    %{_datadir}/icons/hicolor/*
    %{_datadir}/pixmaps/*
    %{_datadir}/mime/packages/*
    %{_datadir}/thumbnailers/*
    %{python3_sitelib}/freecad/*
%if %{with tests}
    %tests_resultdir/*
%endif


%files data
    %{_datadir}/%{name}/
    %{_docdir}/%{name}/LICENSE.html
    %{_docdir}/%{name}/ThirdPartyLibraries.html
    %{_docdir}/%{name}/URWGothic-LICENSE.OFL

%files libondselsolver-devel
    %{_datadir}/pkgconfig/OndselSolver.pc
    %{_includedir}/OndselSolver/*

%changelog
* Sun May 24 2026 ilf-S <ilf-S@users.noreply.github.com> - 1:1.2.0~pre-1
- Sync with upstream FreeCAD spec
- Fix F43/Python 3.14 build: replace obsolete PYCXX_INCLUDE_DIR/
  PYCXX_SOURCE_DIR (which mixed system PyCXX source with bundled headers and
  conflicted on ucs4_null_string) with FREECAD_USE_EXTERNAL_PYCXX; keep
  external (Fedora python3-pycxx) as default, bundled available via
  --with bundled_pycxx
- Optimize %%check: single ctest run under Xvfb instead of two invocations
- Add python3-ply runtime requirement (from upstream)

* Thu Jan 01 2026 ilf-S <ilf-S@users.noreply.github.com> - 1:1.1.0~dev-1
- Initial nightly build with gmsh and netgen support
