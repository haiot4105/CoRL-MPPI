FROM ubuntu:24.04 AS base

ARG USERNAME=devuser
ARG USER_UID=1000
ARG USER_GID=1000

RUN apt-get update && apt-get install -y --no-install-recommends apt-utils sudo && \
    echo 'debconf debconf/frontend select Noninteractive' | debconf-set-selections && \
    apt-get install -y -q && \
    rm -rf /var/lib/apt/lists/*

RUN apt-get update && \
    apt-get install -y \
    build-essential \
    python3-tk \
    python3-pip \
    cmake && \
    rm -rf /var/lib/apt/lists/*

RUN apt-get update && \
    apt-get install -y \
    tmux \
    ranger \
    wget \
    neovim \
    nano \
    htop \
    ninja-build \
    clang \
    clangd \
    iputils-ping \
    libgl1 \
    libopenblas-dev && \
    rm -rf /var/lib/apt/lists/*


RUN apt-get update && apt-get install -y --no-install-recommends \
    texlive-latex-base \
    texlive-latex-recommended \
    texlive-fonts-recommended \
    texlive-latex-extra \
    texlive-fonts-extra \
    dvipng \
    cm-super \
    ghostscript \
    && rm -rf /var/lib/apt/lists/*

RUN apt-get update && \
    apt-get upgrade -y && \
    rm -rf /var/lib/apt/lists/*

RUN pip3 install \
    numpy \
    scipy \
    lxml \
    argparse \
    pandas \
    numba \
    matplotlib \
    seaborn \
    tqdm \
    yaml-1.3 \
    pyyaml \
    pynput \
    vidgear \
    opencv-python \
    opencv-contrib-python \
    jinja2 \
    filterpy \
    drawsvg \
    cairosvg \
    jupyter \
    onnxruntime \
    optuna \
    optuna-dashboard \
    ninja --break-system-packages

RUN pip3 install pytest hypothesis --break-system-packages




RUN set -eux; \
    if [ "${USER_UID}" = "1000" ] && [ "${USER_GID}" = "1000" ]; then \
        echo "Using existing ubuntu user/group (1000:1000)"; \
        usermod -l "${USERNAME}" ubuntu; \
        usermod -d "/home/${USERNAME}" -m "${USERNAME}"; \
        groupmod -n "${USERNAME}" ubuntu; \
    else \
        echo "Creating ${USERNAME} with UID=${USER_UID} GID=${USER_GID}"; \
        if getent group "${USER_GID}" >/dev/null; then \
            old_group="$(getent group "${USER_GID}" | cut -d: -f1)"; \
            groupdel "${old_group}" || true; \
        fi; \
        groupadd --gid "${USER_GID}" "${USERNAME}"; \
        if getent passwd "${USER_UID}" >/dev/null; then \
            old_user="$(getent passwd "${USER_UID}" | cut -d: -f1)"; \
            userdel -r "${old_user}" || true; \
        fi; \
        useradd --uid "${USER_UID}" --gid "${USER_GID}" -m -s /bin/bash "${USERNAME}"; \
    fi; \
    echo "${USERNAME} ALL=(root) NOPASSWD:ALL" > "/etc/sudoers.d/${USERNAME}"; \
    chmod 0440 "/etc/sudoers.d/${USERNAME}"




WORKDIR /home/$USERNAME

USER $USERNAME
RUN sh -c "$(wget -O- https://github.com/deluan/zsh-in-docker/releases/download/v1.2.0/zsh-in-docker.sh)" -- \
    -p git \
    -p https://github.com/zsh-users/zsh-autosuggestions \
    -p https://github.com/zsh-users/zsh-completions \
    -p https://github.com/zsh-users/zsh-syntax-highlighting 


FROM base AS mppi-rl-build

# Install or-tools
WORKDIR /home/$USERNAME/
RUN git clone https://github.com/google/or-tools
WORKDIR /home/$USERNAME/or-tools
RUN git fetch --all --tags --prune
RUN git checkout tags/v9.11 -b v9.11
RUN cmake -S . -B build -DBUILD_DEPS=ON
RUN cmake --build build --config Release --target all -j8 -v
RUN sudo cmake --build build --config Release --target install -v

# Install lib for xml configs
WORKDIR /home/$USERNAME/
RUN git clone https://github.com/haiot4105/multi-agent-nav-lib.git -b main
WORKDIR /home/$USERNAME/multi-agent-nav-lib
RUN pip install . --break-system-packages


# Install onnxruntime
WORKDIR /home/$USERNAME/
RUN git clone https://github.com/microsoft/onnxruntime.git
WORKDIR /home/$USERNAME/onnxruntime
RUN git fetch --all --tags --prune
RUN git checkout tags/v1.22.2 -b v1.22.2
RUN ./build.sh --config Release --build_shared_lib --parallel --compile_no_warning_as_error --skip_submodule_sync
WORKDIR  /home/$USERNAME/onnxruntime/build/Linux/Release
RUN sudo cmake --build . --target install
RUN sudo ldconfig

# Install mppi-rl
RUN mkdir -p /home/$USERNAME/mppi-rl-project/src
RUN mkdir -p /home/$USERNAME/mppi-rl-project/experiments
COPY --chown=$USERNAME ./mppi-rl-src/mppi-rl /home/$USERNAME/mppi-rl-project/src
WORKDIR /home/$USERNAME/mppi-rl-project/src
RUN pip install . --break-system-packages -v


FROM mppi-rl-build AS mppi-rl-dev
WORKDIR /home/$USERNAME/mppi-rl-project
ENTRYPOINT [ "/bin/zsh" ]



